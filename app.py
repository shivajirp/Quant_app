import asyncio
from ingestion.binance_ws import start_stream
from storage.buffer import TickBuffer
from analytics.resample import resample_ticks
from analytics.pair import compute_pair_metrics
from storage.state import STATE
from datetime import datetime
from storage.shared_store import init_db
from storage.shared_store import write_metrics
from analytics.adf import adf_test


try:
    init_db()
    print("[INFO] Database initialized")
except Exception as e:
    print(f"[ERROR] Failed to initialize database: {e}")
    exit(1)

buffer = TickBuffer()

def on_tick(tick):
    buffer.add_tick(tick)

async def main():
    symbols = ["btcusdt", "ethusdt"]
    asyncio.create_task(start_stream(symbols, on_tick))

    while True:
        await asyncio.sleep(5)  # analytics refresh rate

        df_a = buffer.get_df("BTCUSDT")
        df_b = buffer.get_df("ETHUSDT")

        bars_a = resample_ticks(df_a, "1s")
        bars_b = resample_ticks(df_b, "1s")

        metrics = compute_pair_metrics(bars_a, bars_b, window=30)

        if not metrics:
            continue   # VERY IMPORTANT

        # compute ADF every cycle (safe + simple)
        metrics["adf"] = adf_test(metrics["spread"])

        required_keys = {"beta", "spread", "zscore", "correlation", "adf"}

        if required_keys.issubset(metrics.keys()):
            write_metrics(metrics)

            print(
                f"β={metrics['beta']:.2f}, "
                f"z={metrics['zscore'].iloc[-1]:.2f}, "
                f"corr={metrics['correlation'].iloc[-1]:.2f}, "
                f"ADF p={metrics['adf']['p_value']:.4f}"
            )


if __name__ == "__main__":
    asyncio.run(main())

import asyncio
from ingestion.binance_ws import start_stream
from storage.buffer import TickBuffer

buffer = TickBuffer()


def on_tick(tick):
    buffer.add_tick(tick)
    print(tick)  # temporary logging


if __name__ == "__main__":
    symbols = ["btcusdt", "ethusdt"]

    asyncio.run(
        start_stream(symbols, on_tick)
    )

import asyncio
import json
import websockets
from datetime import datetime

BINANCE_WS_URL = "wss://fstream.binance.com/ws"


def normalize_trade(msg: dict) -> dict:
    """
    Convert Binance trade message to internal tick format
    """
    return {
        "symbol": msg["s"],
        "ts": datetime.fromtimestamp(msg["T"] / 1000).isoformat(),
        "price": float(msg["p"]),
        "qty": float(msg["q"]),
    }


async def stream_trades(symbol: str, on_tick):
    """
    Connects to Binance and streams trades for ONE symbol
    """
    url = f"{BINANCE_WS_URL}/{symbol.lower()}@trade"

    async with websockets.connect(url) as ws:
        print(f"[CONNECTED] {symbol}")

        async for message in ws:
            data = json.loads(message)

            if data.get("e") == "trade":
                tick = normalize_trade(data)
                on_tick(tick)


async def start_stream(symbols, on_tick):
    """
    Starts WebSocket streams for multiple symbols
    """
    tasks = []
    for sym in symbols:
        tasks.append(stream_trades(sym, on_tick))

    await asyncio.gather(*tasks)

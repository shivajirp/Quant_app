import pandas as pd
from collections import defaultdict

class TickBuffer:
    def __init__(self):
        self.data = defaultdict(
            lambda: pd.DataFrame(columns=["ts", "price", "qty"])
        )

    def add_tick(self, tick: dict):
        df = self.data[tick["symbol"]]

        new_row = pd.DataFrame(
            [[pd.to_datetime(tick["ts"]), tick["price"], tick["qty"]]],
            columns=df.columns,
        )

        self.data[tick["symbol"]] = pd.concat(
            [df, new_row], ignore_index=True
        )

    def get_df(self, symbol: str) -> pd.DataFrame:
        df = self.data[symbol]
        if df.empty:
            return df
        return df.set_index("ts").sort_index()

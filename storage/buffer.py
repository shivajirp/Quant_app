import pandas as pd
from collections import defaultdict

class TickBuffer:
    def __init__(self):
        self.data = defaultdict(
            lambda: pd.DataFrame(columns=["ts", "price", "qty"])
        )

    def add_tick(self, tick: dict):
        df = self.data[tick["symbol"]]

        self.data[tick["symbol"]] = pd.concat(
            [
                df,
                pd.DataFrame(
                    [[tick["ts"], tick["price"], tick["qty"]]],
                    columns=df.columns,
                ),
            ],
            ignore_index=True,
        )

    def get_symbol_data(self, symbol: str) -> pd.DataFrame:
        return self.data[symbol]

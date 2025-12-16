from analytics.statarb import hedge_ratio, spread, zscore, rolling_corr

def align_series(df_a, df_b):
    """
    Align two price series on common timestamps
    """
    joined = df_a[["price"]].join(
        df_b[["price"]],
        how="inner",
        lsuffix="_a",
        rsuffix="_b",
    )
    return joined.dropna()


def compute_pair_metrics(
    bars_a,
    bars_b,
    window=30
):
    aligned = align_series(bars_a, bars_b)

    if len(aligned) < window:
        return None

    y = aligned["price_a"]
    x = aligned["price_b"]

    beta = hedge_ratio(y, x)
    spr = spread(y, x, beta)
    z = zscore(spr, window)
    corr = rolling_corr(y, x, window)

    return {
        "beta": beta,
        "spread": spr,
        "zscore": z,
        "correlation": corr,
    }


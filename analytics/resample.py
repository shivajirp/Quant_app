def resample_ticks(df, timeframe: str):
    """
    timeframe: '1s', '1min', '5min'
    """
    if df.empty:
        return df

    ohlc = df["price"].resample(timeframe).last()
    volume = df["qty"].resample(timeframe).sum()

    return ohlc.to_frame("price").join(
        volume.to_frame("volume")
    ).dropna()

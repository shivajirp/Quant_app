import numpy as np
import statsmodels.api as sm

def hedge_ratio(y, x):
    x = sm.add_constant(x)
    model = sm.OLS(y, x).fit()
    return model.params[1]

def spread(y, x, beta):
    return y - beta * x

def zscore(series, window=30):
    mean = series.rolling(window).mean()
    std = series.rolling(window).std()
    return (series - mean) / std

def rolling_corr(y, x, window=30):
    return y.rolling(window).corr(x)

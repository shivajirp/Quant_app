from statsmodels.tsa.stattools import adfuller

def adf_test(series):
    result = adfuller(series.dropna())
    return {
        "statistic": result[0],
        "p_value": result[1],
        "used_lags": result[2],
        "n_obs": result[3],
        "critical_values": result[4],
    }

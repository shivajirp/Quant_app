import streamlit as st
import plotly.graph_objects as go
# from storage.state import STATE
from storage.shared_store import read_metrics
import pandas as pd
import time


if "adf_result" not in st.session_state:
    st.session_state.adf_result = None


# st.write("Raw metrics keys:", metrics.keys() if metrics else None)
st.set_page_config(layout="wide")
st.title("Real-Time Stat-Arb Analytics")

st.sidebar.header("Controls")

timeframe = st.sidebar.selectbox(
    "Timeframe",
    ["1s", "1min", "5min"]
)

window = st.sidebar.slider(
    "Rolling Window",
    min_value=10,
    max_value=100,
    value=30
)

auto_refresh = st.sidebar.checkbox("Auto refresh", True)

metrics = read_metrics()

if not metrics or "spread" not in metrics:
    st.warning("Waiting for analytics to stabilize...")
    st.warning("Please rerun after 40-60 seconds...")
    st.stop()



# Visualize prices
# metrics = STATE.metrics

def json_to_series(data):
    df = pd.DataFrame(data)
    df["ts"] = pd.to_datetime(df["ts"])
    return pd.Series(df["value"].values, index=df["ts"])

spread = json_to_series(metrics["spread"])
zscore = json_to_series(metrics["zscore"])
corr = json_to_series(metrics["correlation"])



st.subheader("Spread")
fig_spread = go.Figure()
fig_spread.add_trace(
    go.Scatter(
        x=spread.index,
        y=spread.values,
        mode="lines",
        name="Spread"
    )
)
st.plotly_chart(fig_spread, use_container_width=True)


# Z-score + threshold visualization
st.subheader("Z-Score")

threshold = st.sidebar.slider("Z Threshold", 0.5, 3.0, 2.0)

fig_z = go.Figure()
fig_z.add_trace(
    go.Scatter(
        x=zscore.index,
        y=zscore.values,
        name="Z-Score"
    )
)

fig_z.add_hline(y=threshold, line_dash="dash", line_color="red")
fig_z.add_hline(y=-threshold, line_dash="dash", line_color="red")

st.plotly_chart(fig_z, use_container_width=True)

if abs(zscore.iloc[-1]) > threshold:
    st.error(f"⚠️ Z-score breach: {zscore.iloc[-1]:.2f}")


# Rolling correlation view
st.subheader("Rolling Correlation")

fig_corr = go.Figure()
fig_corr.add_trace(
    go.Scatter(
        x=corr.index,
        y=corr.values,
        name="Correlation"
    )
)

st.plotly_chart(fig_corr, use_container_width=True)


st.subheader("ADF Test (Stationarity Check)")
# Button to trigger ADF display
if st.button("Run ADF Test"):
    st.session_state.adf_result = metrics.get("adf")

adf = st.session_state.adf_result

if adf is None:
    st.info("Click the button to run ADF test.")
else:
    st.json(adf)

    if adf["p_value"] < 0.05:
        st.success("Spread is stationary (mean-reverting)")
    else:
        st.warning("Spread may NOT be stationary")



st.subheader("Export Analytics")

export_df = pd.DataFrame({
    "spread": spread,
    "zscore": zscore,
    "correlation": corr
})

csv = export_df.to_csv().encode("utf-8")


st.download_button(
    "Download Analytics CSV",
    csv,
    file_name="statarb_analytics.csv",
    mime="text/csv"
)


# Auto refresh
if auto_refresh:
    REFRESH_SECONDS = 3
    time.sleep(REFRESH_SECONDS)
    st.rerun()



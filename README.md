# Real-Time Quant Analytics App

## Objective
Build a small end-to-end analytical application that ingests real-time market data, performs quantitative analytics, and visualizes results interactively.

This project demonstrates real-time data handling, sampling, statistical analysis, and clean system design.

---

## Architecture Overview

### Data Flow
Binance WebSocket  
→ Async Ingestion (Python)  
→ In-Memory Tick Buffer (Pandas)  
→ Resampling (1s / 1m / 5m)  
→ Analytics Engine  
→ SQLite (Shared State)  
→ Streamlit Dashboard

### Key Design Points
- Ingestion, analytics, storage, and visualization are decoupled
- No shared in-memory state between backend and frontend
- SQLite used as a lightweight shared store (Redis-like role)
- Designed for easy extensibility (new data sources or analytics)

---

## Data Ingestion
- Source: Binance Futures WebSocket (`@trade` stream)
- Fields used: timestamp, symbol, price, quantity
- Ingestion implemented using `asyncio` for concurrent streams
- Default symbols used: **BTCUSDT and ETHUSDT**
  - The design supports changing symbols with minimal modification

---

## Sampling
- Tick data is resampled into fixed intervals:
  - 1 second
  - 1 minute
  - 5 minutes
- Price: last trade price in interval  
- Volume: sum of quantities

---

## Analytics Implemented

### Hedge Ratio (OLS)
- Ordinary Least Squares regression
- Used to estimate hedge ratio between two assets

### Spread
Spread = Price_A − β × Price_B


### Z-Score
- Rolling mean and standard deviation of spread
- Used for divergence detection and alerts

### Rolling Correlation
- Measures stability of the asset relationship
- Computed using a rolling window

### ADF Test (On-Demand)
- Augmented Dickey-Fuller test on spread
- Triggered via UI button
- Used to check stationarity (mean-reversion validity)

---

## Live Analytics Behavior
- Tick ingestion: continuous
- Analytics recomputation: periodic
- UI refresh: throttled
- ADF test: user-triggered

---

## Alerting
- User-defined Z-score threshold
- Visual alert when `|Z|` exceeds the threshold

---

## Data Export
- CSV export of:
  - Spread
  - Z-score
  - Rolling correlation

---

## Frontend
- Built using Streamlit
- Interactive charts using Plotly
- Features:
  - Zoom, pan, hover
  - Live updates
  - Persistent UI state using `st.session_state`

---

## Project Structure
.
├── app.py # Backend ingestion + analytics
├── dashboard.py # Streamlit UI
├── ingestion/
│ └── binance_ws.py
├── storage/
│ ├── buffer.py
│ └── shared_store.py
├── analytics/
│ ├── resample.py
│ ├── statarb.py
│ ├── pair.py
│ └── adf.py
├── requirements.txt
├── README.md
└── architecture.png


---

## How to Run
```bash
pip install -r requirements.txt
python app.py
wait for 40-60 seconds for initial data accumulation.
streamlit run dashboard.py



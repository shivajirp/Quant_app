import sqlite3
import json
from datetime import datetime

DB_PATH = "state.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY,
            updated_at TEXT,
            payload TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    conn.commit()
    conn.close()


def write_metrics(metrics: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM metrics")
    c.execute(
        "INSERT INTO metrics (updated_at, payload) VALUES (?, ?)",
        (datetime.utcnow().isoformat(), json.dumps(serialize(metrics)))
    )
    conn.commit()
    conn.close()

def read_metrics():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT payload FROM metrics LIMIT 1")
    row = c.fetchone()
    conn.close()
    return json.loads(row[0]) if row else None


def write_config(key, value):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
        (key, value)
    )
    conn.commit()
    conn.close()

def read_config(key):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT value FROM config WHERE key = ?", (key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None


def series_to_json(series):
    return [
        {
            "ts": ts.isoformat(),
            "value": float(val)
        }
        for ts, val in series.items()
    ]


# def serialize(metrics):
#     return {
#         "beta": metrics["beta"],
#         "spread": metrics["spread"].tail(200).to_dict(),
#         "zscore": metrics["zscore"].tail(200).to_dict(),
#         "correlation": metrics["correlation"].tail(200).to_dict(),
#     }

def serialize(metrics):
    return {
        "beta": float(metrics["beta"]),
        "spread": series_to_json(metrics["spread"].tail(200)),
        "zscore": series_to_json(metrics["zscore"].tail(200)),
        "correlation": series_to_json(metrics["correlation"].tail(200)),
        "adf": metrics["adf"],
    }



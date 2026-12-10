"""Read the raw CSV into a SQLite table called `trips`."""
from __future__ import annotations

import sqlite3

import pandas as pd

COLUMNS = ["pickup", "dropoff", "passengers", "distance", "fare", "tip", "tolls",
           "total", "color", "payment", "pickup_zone", "dropoff_zone",
           "pickup_borough", "dropoff_borough"]


def read_trips(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"input is missing column(s): {sorted(missing)}")
    df = df[COLUMNS].copy()
    df.insert(0, "trip_id", range(1, len(df) + 1))
    return df


def to_sqlite(df: pd.DataFrame, conn: sqlite3.Connection | None = None) -> sqlite3.Connection:
    conn = conn or sqlite3.connect(":memory:")
    df.to_sql("trips", conn, index=False, if_exists="replace")
    return conn

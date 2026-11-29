"""Shared test helpers."""

from __future__ import annotations

from typing import Any

import pandas as pd


def make_trips(*overrides: dict[str, Any]) -> pd.DataFrame:
    """Build a small trips DataFrame. Each override dict changes one row's defaults."""
    base: dict[str, Any] = {
        "tpep_pickup_datetime": pd.Timestamp("2024-03-15 08:00:00"),
        "tpep_dropoff_datetime": pd.Timestamp("2024-03-15 08:30:00"),
        "passenger_count": 1,
        "trip_distance": 10.0,
        "PULocationID": 161,
        "fare_amount": 30.0,
        "tip_amount": 5.0,
        "total_amount": 40.0,
    }
    return pd.DataFrame([{**base, **row} for row in overrides])

"""Unit tests for the cleaning rules."""

from __future__ import annotations

import pandas as pd

from conftest import make_trips
from nyc_taxi.cleaning import clean_trips
from nyc_taxi.config import Settings


def test_clean_trips_removes_invalid_rows() -> None:
    """Each bad row breaks exactly one rule; only the good row must survive."""
    df = make_trips(
        {},  # valid
        {"trip_distance": 0.0},  # too short
        {"fare_amount": -5.0},  # negative fare
        {"passenger_count": 0},  # no passengers
        {"tpep_dropoff_datetime": pd.Timestamp("2024-03-15 07:00:00")},  # dropoff before pickup
        {"tpep_pickup_datetime": pd.Timestamp("2023-12-31 23:00:00")},  # outside date range
        {"tpep_pickup_datetime": pd.NaT},  # null pickup
    )

    cleaned = clean_trips(df, Settings())

    assert len(cleaned) == 1
    assert cleaned.loc[0, "trip_distance"] == 10.0


def test_clean_trips_drops_duplicates() -> None:
    """Two identical rows must collapse into one."""
    df = make_trips({}, {})

    assert len(clean_trips(df, Settings())) == 1

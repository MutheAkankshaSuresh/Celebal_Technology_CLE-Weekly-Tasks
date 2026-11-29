"""Silver step: derived columns."""

from __future__ import annotations

import pandas as pd

from nyc_taxi.columns import DISTANCE, DROPOFF, PICKUP


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Add duration, speed and calendar columns. Expects cleaned data."""
    duration_min = (df[DROPOFF] - df[PICKUP]).dt.total_seconds() / 60
    return df.assign(
        trip_duration_minutes=duration_min,
        avg_speed=df[DISTANCE] / (duration_min / 60),
        pickup_date=df[PICKUP].dt.date,
        pickup_hour=df[PICKUP].dt.hour,
        pickup_month=df[PICKUP].dt.month,
        day_of_week=df[PICKUP].dt.day_name(),
    )

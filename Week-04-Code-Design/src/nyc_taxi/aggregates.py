"""Gold step: summary tables built from the Silver data."""

from __future__ import annotations

import pandas as pd

from nyc_taxi.columns import DISTANCE, FARE, PICKUP_ZONE, TIP, TOTAL


def daily_summary(silver: pd.DataFrame) -> pd.DataFrame:
    """Trips, revenue, average distance and tip per day."""
    out = silver.groupby("pickup_date", as_index=False).agg(
        trips=(TOTAL, "size"),
        revenue=(TOTAL, "sum"),
        avg_distance=(DISTANCE, "mean"),
        avg_tip=(TIP, "mean"),
    )
    return out.round(2)


def hourly_demand(silver: pd.DataFrame) -> pd.DataFrame:
    """Trips and average fare per hour of day and day of week."""
    out = silver.groupby(["pickup_hour", "day_of_week"], as_index=False).agg(
        trips=(TOTAL, "size"),
        avg_fare=(FARE, "mean"),
    )
    return out.round(2)


def top_pickup_zones(silver: pd.DataFrame) -> pd.DataFrame:
    """Trips and revenue per pickup zone, busiest first."""
    out = silver.groupby(PICKUP_ZONE, as_index=False).agg(
        trips=(TOTAL, "size"),
        revenue=(TOTAL, "sum"),
    )
    return out.sort_values("trips", ascending=False).round(2).reset_index(drop=True)

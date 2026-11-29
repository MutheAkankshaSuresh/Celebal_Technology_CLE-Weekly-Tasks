"""Silver step: remove duplicates, nulls and invalid trips.

Rules are the same as 03_silver_gold.py, but thresholds come from Settings.
"""

from __future__ import annotations

import logging

import pandas as pd

from nyc_taxi.columns import DISTANCE, DROPOFF, FARE, PASSENGERS, PICKUP, TOTAL
from nyc_taxi.config import Settings

logger = logging.getLogger(__name__)


def valid_trip_mask(df: pd.DataFrame, settings: Settings) -> pd.Series:
    """Boolean mask: True for rows that pass every business rule."""
    start = pd.Timestamp(settings.start_date)
    end = pd.Timestamp(settings.end_date_exclusive)
    return (
        (df[PICKUP] >= start)
        & (df[PICKUP] < end)
        & (df[DROPOFF] > df[PICKUP])
        & df[DISTANCE].between(settings.min_distance, settings.max_distance)
        & (df[FARE] > 0)
        & (df[TOTAL] > 0)
        & df[PASSENGERS].between(settings.min_passengers, settings.max_passengers)
    )


def clean_trips(df: pd.DataFrame, settings: Settings) -> pd.DataFrame:
    """Return a cleaned copy of `df` (duplicates, nulls and invalid rows removed)."""
    deduped = df.drop_duplicates().dropna(subset=[PICKUP, DROPOFF])
    cleaned = deduped.loc[valid_trip_mask(deduped, settings)].reset_index(drop=True)
    logger.info("Cleaning kept %s of %s rows", f"{len(cleaned):,}", f"{len(df):,}")
    return cleaned

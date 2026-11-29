"""Unit test for derived columns."""

from __future__ import annotations

import datetime

from conftest import make_trips
from nyc_taxi.transforms import add_derived_columns


def test_add_derived_columns() -> None:
    """A 10-mile trip lasting 30 minutes -> 30 min, 20 mph, Friday 15 March, 08:00."""
    result = add_derived_columns(make_trips({})).iloc[0]

    assert result["trip_duration_minutes"] == 30
    assert result["avg_speed"] == 20
    assert result["pickup_date"] == datetime.date(2024, 3, 15)
    assert result["pickup_hour"] == 8
    assert result["pickup_month"] == 3
    assert result["day_of_week"] == "Friday"

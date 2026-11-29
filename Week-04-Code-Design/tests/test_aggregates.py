"""Unit tests for the Gold tables."""

from __future__ import annotations

from conftest import make_trips
from nyc_taxi.aggregates import daily_summary, top_pickup_zones
from nyc_taxi.transforms import add_derived_columns


def test_daily_summary_counts_and_revenue() -> None:
    """Two trips on the same day -> one row with trips=2 and revenue summed."""
    silver = add_derived_columns(make_trips({"total_amount": 40.0}, {"total_amount": 20.0}))

    result = daily_summary(silver)

    assert len(result) == 1
    assert result.loc[0, "trips"] == 2
    assert result.loc[0, "revenue"] == 60.0


def test_top_pickup_zones_is_sorted_busiest_first() -> None:
    """Zone 161 has 2 trips, zone 237 has 1 -> 161 must come first."""
    silver = add_derived_columns(
        make_trips({"PULocationID": 237}, {"PULocationID": 161}, {"PULocationID": 161})
    )

    result = top_pickup_zones(silver)

    assert list(result["PULocationID"]) == [161, 237]
    assert list(result["trips"]) == [2, 1]

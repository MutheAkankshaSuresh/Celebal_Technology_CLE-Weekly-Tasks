"""Orchestrates Bronze -> Silver -> Gold and writes the results to disk.

Run:  python -m nyc_taxi.pipeline
"""

from __future__ import annotations

import logging

import pandas as pd

from nyc_taxi.aggregates import daily_summary, hourly_demand, top_pickup_zones
from nyc_taxi.cleaning import clean_trips
from nyc_taxi.config import Settings
from nyc_taxi.ingest import IngestError, find_input_files, read_trip_file
from nyc_taxi.logging_setup import configure_logging
from nyc_taxi.transforms import add_derived_columns

logger = logging.getLogger(__name__)


def build_silver(settings: Settings) -> tuple[pd.DataFrame, int]:
    """Read every raw file, clean it and return (silver_df, bronze_row_count)."""
    files = find_input_files(settings.input_dir, settings.file_pattern)
    if not files:
        raise IngestError(f"No files matching {settings.file_pattern} in {settings.input_dir}")

    bronze_rows = 0
    cleaned_parts: list[pd.DataFrame] = []
    for path in files:
        raw = read_trip_file(path, settings.row_limit_per_file)
        bronze_rows += len(raw)
        cleaned_parts.append(add_derived_columns(clean_trips(raw, settings)))
    return pd.concat(cleaned_parts, ignore_index=True), bronze_rows


def write_outputs(silver: pd.DataFrame, bronze_rows: int, settings: Settings) -> dict[str, int]:
    """Save Silver, Gold and the cleaning summary. Returns the summary numbers."""
    out = settings.output_dir
    (out / "gold").mkdir(parents=True, exist_ok=True)

    silver.to_parquet(out / "silver_yellow_trips.parquet", index=False)
    daily_summary(silver).to_parquet(out / "gold" / "daily_summary.parquet", index=False)
    hourly_demand(silver).to_parquet(out / "gold" / "hourly_demand.parquet", index=False)
    top_pickup_zones(silver).to_parquet(out / "gold" / "top_pickup_zones.parquet", index=False)

    summary = {
        "bronze_rows": bronze_rows,
        "silver_rows": len(silver),
        "removed_rows": bronze_rows - len(silver),
    }
    pd.DataFrame([summary]).to_csv(out / "cleaning_summary.csv", index=False)
    return summary


def run_pipeline(settings: Settings) -> dict[str, int]:
    """Run the whole pipeline and return the cleaning summary."""
    silver, bronze_rows = build_silver(settings)
    summary = write_outputs(silver, bronze_rows, settings)
    logger.info("Pipeline finished: %s", summary)
    return summary


def main() -> int:
    """Command-line entry point. Returns a process exit code."""
    settings = Settings.from_env()
    configure_logging(settings.log_level)
    try:
        run_pipeline(settings)
    except IngestError as exc:
        logger.error("Pipeline failed: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

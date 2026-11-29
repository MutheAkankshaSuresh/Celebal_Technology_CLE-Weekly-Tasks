"""Bronze step: find and read the raw Parquet files."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from nyc_taxi.columns import TRIP_COLUMNS

logger = logging.getLogger(__name__)


class IngestError(RuntimeError):
    """Raised when raw data cannot be found or read."""


def find_input_files(input_dir: Path, pattern: str) -> list[Path]:
    """Return the sorted list of raw files matching `pattern` inside `input_dir`."""
    files = sorted(input_dir.glob(pattern))
    logger.info("Found %d input file(s) in %s", len(files), input_dir)
    return files


def read_trip_file(path: Path, row_limit: int | None = None) -> pd.DataFrame:
    """Read one raw Parquet file, keep the trip columns and tag the source file."""
    if not path.exists():
        raise IngestError(f"Input file not found: {path}")
    try:
        df = pd.read_parquet(path, columns=TRIP_COLUMNS)
    except (OSError, ValueError, KeyError) as exc:
        logger.error("Could not read %s: %s", path.name, exc)
        raise IngestError(f"Could not read {path.name}") from exc

    if row_limit is not None:
        df = df.head(row_limit)
    df["source_file"] = path.name
    logger.info("Read %s rows from %s", f"{len(df):,}", path.name)
    return df

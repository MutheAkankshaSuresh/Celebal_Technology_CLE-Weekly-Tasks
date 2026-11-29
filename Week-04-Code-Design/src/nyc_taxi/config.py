"""Settings live here, not inside the logic (config vs code).

Values come from environment variables (optionally loaded from a .env file).
Anything not set falls back to the defaults below.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

from dotenv import load_dotenv

T = TypeVar("T")


def _get(name: str, default: T, cast: Callable[[str], T]) -> T:
    """Read env var `name`, convert it with `cast`, or return `default` if unset."""
    raw = os.getenv(name)
    return default if raw is None or raw.strip() == "" else cast(raw.strip())


@dataclass(frozen=True)
class Settings:
    """All tunable values of the pipeline."""

    input_dir: Path = Path("data")
    output_dir: Path = Path("output")
    file_pattern: str = "yellow_tripdata_*.parquet"
    start_date: str = "2024-01-01"
    end_date_exclusive: str = "2024-07-01"
    min_distance: float = 0.1
    max_distance: float = 100.0
    min_passengers: int = 1
    max_passengers: int = 6
    row_limit_per_file: int | None = None
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> Settings:
        """Build Settings from environment variables (and a .env file if present)."""
        load_dotenv()
        d = cls()
        row_limit = _get("NYC_ROW_LIMIT_PER_FILE", 0, int)
        return cls(
            input_dir=_get("NYC_INPUT_DIR", d.input_dir, Path),
            output_dir=_get("NYC_OUTPUT_DIR", d.output_dir, Path),
            file_pattern=_get("NYC_FILE_PATTERN", d.file_pattern, str),
            start_date=_get("NYC_START_DATE", d.start_date, str),
            end_date_exclusive=_get("NYC_END_DATE_EXCLUSIVE", d.end_date_exclusive, str),
            min_distance=_get("NYC_MIN_DISTANCE", d.min_distance, float),
            max_distance=_get("NYC_MAX_DISTANCE", d.max_distance, float),
            min_passengers=_get("NYC_MIN_PASSENGERS", d.min_passengers, int),
            max_passengers=_get("NYC_MAX_PASSENGERS", d.max_passengers, int),
            row_limit_per_file=row_limit if row_limit > 0 else None,
            log_level=_get("NYC_LOG_LEVEL", d.log_level, str).upper(),
        )

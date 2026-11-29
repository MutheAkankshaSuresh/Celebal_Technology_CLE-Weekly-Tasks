# Week 4 – Code Design Principles (NYC Taxi Pipeline)

**Celebal Technologies – CLE Learning Roadmap** | Tools: VS Code, pytest, ruff  
**Deliverable:** a refactored, tested Python module – the Week 2 notebooks turned into a clean package.

## What changed from Week 2

| Week 2 (notebooks) | Week 4 (this package) |
|---|---|
| One long script per layer | Small modules, one job each |
| Thresholds hard-coded (`0.1`, `100`, `1..6`, dates) | Settings in `config.py`, overridable with environment variables / `.env` |
| `print()` | `logging` |
| No tests | 7 pytest tests |
| No linting or type hints | ruff-clean code with type hints on every function |

## Task checklist

| Task | Requirement | Where |
|------|-------------|-------|
| 4.1 | Refactor the Week 2 script into modules and functions | `src/nyc_taxi/` |
| 4.2 | Move settings to a config file / environment variables | `config.py`, `.env.example` |
| 4.3 | Write 3 pytest unit tests | `tests/` (7 tests) |
| 4.4 | Add ruff linting and type hints | `pyproject.toml` (`[tool.ruff]`), annotations everywhere |

## Structure

```
week4-code-design/
├── pyproject.toml          # package info + ruff + pytest settings
├── requirements.txt
├── .env.example            # copy to .env to change settings
├── data/                   # put the raw .parquet files here (git-ignored)
├── src/nyc_taxi/
│   ├── columns.py          # column names (DRY)
│   ├── config.py           # Settings dataclass, reads env vars
│   ├── logging_setup.py    # logging configuration
│   ├── ingest.py           # Bronze: find and read raw files
│   ├── cleaning.py         # Silver: duplicates, nulls, invalid trips
│   ├── transforms.py       # Silver: derived columns
│   ├── aggregates.py       # Gold: daily, hourly, top zones
│   └── pipeline.py         # orchestration + command-line entry point
└── tests/
    ├── conftest.py         # helper that builds small test data
    ├── test_cleaning.py
    ├── test_transforms.py
    ├── test_aggregates.py
    └── test_config.py
```

## Design principles applied

- **Single responsibility (SOLID – S):** each module does one thing – `cleaning.py` only cleans, `ingest.py` only reads.
- **DRY:** column names live in `columns.py`; the env-var reader `_get()` is written once and reused for every setting.
- **Config vs code:** thresholds and paths are settings, not logic. Change `NYC_MAX_DISTANCE=50` without touching code.
- **Pure functions:** `clean_trips`, `add_derived_columns` and the aggregates take a DataFrame and return a new one, so they are easy to test.
- **Fail clearly:** missing or unreadable files raise `IngestError`, are logged, and the program exits with code 1.

## How to run

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
copy .env.example .env      # optional: edit settings

# put yellow_tripdata_2024-0X.parquet files into data/
python -m nyc_taxi.pipeline
```
Output goes to `output/`: `silver_yellow_trips.parquet`, `gold/*.parquet` and `cleaning_summary.csv`.  
Tip: set `NYC_ROW_LIMIT_PER_FILE=200000` in `.env` for a quick run on a laptop (all 6 months use several GB of RAM).

## Tests and linting

```powershell
python -m pytest -v        # run the tests
ruff check .               # lint
ruff format .              # auto-format
```

| Test | What it proves |
|------|----------------|
| `test_clean_trips_removes_invalid_rows` | Each rule (distance, fare, passengers, dates, nulls) removes bad rows |
| `test_clean_trips_drops_duplicates` | Duplicate rows collapse into one |
| `test_add_derived_columns` | Duration, speed, date, hour, month and weekday are correct |
| `test_daily_summary_counts_and_revenue` | Gold daily table sums trips and revenue |
| `test_top_pickup_zones_is_sorted_busiest_first` | Zones are ranked by trips |
| `test_settings_defaults` / `test_settings_read_environment_variables` | Config defaults and env-var overrides work |

## Results

Run on the Jan–Mar 2024 files (first 200,000 rows each): **600,000 raw → 575,640 clean → 24,360 removed**.
The daily trip counts match the Databricks Gold `daily_summary` table, which confirms the refactor keeps the same logic.

## What I learned
- Splitting code into small modules makes it testable and reusable.
- Keeping settings out of the code lets the same code run in different setups.
- Unit tests on tiny hand-made data catch rule mistakes quickly.
- Ruff and type hints catch errors and keep the style consistent.

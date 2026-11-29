# Week 4 – Code Design Principles
### Refactored, Tested and Linted NYC Taxi Pipeline

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-DataFrames-150458?logo=pandas&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-7%20passed-0A9EDC?logo=pytest&logoColor=white)
![ruff](https://img.shields.io/badge/ruff-all%20checks%20passed-D7FF64?logo=ruff&logoColor=black)
![Type hints](https://img.shields.io/badge/type%20hints-100%25%20of%20functions-blue)
![Status](https://img.shields.io/badge/Status-Completed-success)

> **Celebal Technologies – CLE Learning Roadmap | Week 4**
> The Week 2 Databricks cleaning notebooks were refactored into a clean, modular Python package with externalised configuration, automated unit tests (**pytest**) and enforced code quality (**ruff**, type hints).

---

## Table of Contents
1. [Overview](#1-overview)
2. [Task Checklist](#2-task-checklist)
3. [Before vs After](#3-before-vs-after)
4. [Project Structure](#4-project-structure)
5. [Architecture](#5-architecture)
6. [Design Principles Applied](#6-design-principles-applied)
7. [Configuration](#7-configuration)
8. [Setup and Usage](#8-setup-and-usage)
9. [Testing with pytest](#9-testing-with-pytest)
10. [Linting with ruff](#10-linting-with-ruff)
11. [Type Hints](#11-type-hints)
12. [Pipeline Run and Results](#12-pipeline-run-and-results)
13. [Troubleshooting](#13-troubleshooting)
14. [Key Learnings](#14-key-learnings)
15. [Author](#15-author)

---

## 1. Overview

| Item | Detail |
|------|--------|
| **Topic** | Code Design Principles |
| **Tools** | VS Code, pytest, ruff |
| **Concepts** | Modular code, DRY, SOLID basics, config vs code, unit tests, linting |
| **Deliverable** | A refactored, tested Python module |
| **Source** | Cleaning and aggregation logic from the Week 2 notebooks (`03_silver_gold.py`) |

The package reads monthly NYC Yellow Taxi Parquet files, cleans them (Silver), builds summary tables (Gold) and writes the results to disk, with every rule and path controlled by settings rather than hard-coded values.

---

## 2. Task Checklist

| Task | Requirement | Status | Where |
|------|-------------|:------:|-------|
| 4.1 | Refactor the Week 2 script into modules and functions | ✅ | `src/nyc_taxi/` |
| 4.2 | Move settings to a config file or environment variables | ✅ | `config.py`, `.env.example` |
| 4.3 | Write 3 pytest unit tests | ✅ | `tests/` (**7 tests**) |
| 4.4 | Add ruff linting and type hints | ✅ | `pyproject.toml`, all modules |

---

## 3. Before vs After

| Aspect | Week 2 (notebooks) | Week 4 (this package) |
|--------|--------------------|-----------------------|
| Structure | One long script per layer | Small modules, one responsibility each |
| Settings | Thresholds hard-coded in the logic | `Settings` class + environment variables / `.env` |
| Output messages | `print()` | `logging` with levels and timestamps |
| Error handling | None | Custom `IngestError`, clean exit code |
| Testing | None | 7 automated pytest tests |
| Code quality | Not checked | ruff lint + format, type hints on every function |

---

## 4. Project Structure

```
week4-code-design/
├── pyproject.toml            # package metadata, ruff and pytest configuration
├── requirements.txt
├── .env.example              # template for environment settings
├── .gitignore
├── data/                     # place raw .parquet files here (git-ignored)
├── src/
│   └── nyc_taxi/
│       ├── __init__.py
│       ├── columns.py        # column-name constants (DRY)
│       ├── config.py         # Settings dataclass, reads environment variables
│       ├── logging_setup.py  # logging configuration
│       ├── ingest.py         # Bronze: find and read raw files
│       ├── cleaning.py       # Silver: duplicates, nulls, invalid trips
│       ├── transforms.py     # Silver: derived columns
│       ├── aggregates.py     # Gold: daily, hourly, top-zone tables
│       └── pipeline.py       # orchestration + command-line entry point
└── tests/
    ├── conftest.py           # helper that builds small test datasets
    ├── test_cleaning.py
    ├── test_transforms.py
    ├── test_aggregates.py
    └── test_config.py
```

---

## 5. Architecture

```mermaid
flowchart LR
    ENV[".env / environment variables"] --> CFG["config.py<br/>Settings"]
    RAW["data/*.parquet"] --> ING["ingest.py"]
    CFG --> ING
    ING --> CLN["cleaning.py"]
    CFG --> CLN
    CLN --> TRF["transforms.py"]
    TRF --> SIL[("Silver<br/>silver_yellow_trips.parquet")]
    SIL --> AGG["aggregates.py"]
    AGG --> GLD[("Gold<br/>daily / hourly / top zones")]
    SIL --> SUM["cleaning_summary.csv"]
    PIPE["pipeline.py"] -. orchestrates .-> ING
    PIPE -. orchestrates .-> AGG
```

---

## 6. Design Principles Applied

| Principle | How it is applied |
|-----------|-------------------|
| **Single Responsibility (SOLID – S)** | `ingest.py` only reads, `cleaning.py` only cleans, `aggregates.py` only summarises |
| **DRY** | Column names are defined once in `columns.py`; the environment reader `_get()` is written once and reused for every setting |
| **Config vs code** | Distance limits, passenger limits, date range, paths and log level are settings, not logic |
| **Pure functions** | `clean_trips`, `add_derived_columns` and the aggregates take a DataFrame and return a new one, which makes them easy to test |
| **Fail clearly** | Missing or unreadable files raise `IngestError`, are logged, and the program exits with a non-zero code |
| **Separation of concerns** | `pipeline.py` orchestrates; it contains no cleaning rules |

---

## 7. Configuration

Settings are read from environment variables, optionally loaded from a `.env` file. Any value that is not set falls back to the default in `config.py`.

| Variable | Default | Meaning |
|----------|---------|---------|
| `NYC_INPUT_DIR` | `data` | Folder containing the raw Parquet files |
| `NYC_OUTPUT_DIR` | `output` | Folder where results are written |
| `NYC_FILE_PATTERN` | `yellow_tripdata_*.parquet` | Which files to read |
| `NYC_START_DATE` | `2024-01-01` | First valid pickup date |
| `NYC_END_DATE_EXCLUSIVE` | `2024-07-01` | Pickup dates must be before this |
| `NYC_MIN_DISTANCE` / `NYC_MAX_DISTANCE` | `0.1` / `100` | Valid trip distance in miles |
| `NYC_MIN_PASSENGERS` / `NYC_MAX_PASSENGERS` | `1` / `6` | Valid passenger count |
| `NYC_ROW_LIMIT_PER_FILE` | `0` (all rows) | Rows to read per file – useful for quick runs |
| `NYC_LOG_LEVEL` | `INFO` | Logging verbosity |

---

## 8. Setup and Usage

**Windows PowerShell**

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2. Install the package with development tools (pytest, ruff)
pip install -e ".[dev]"

# 3. (Optional) create your own settings file
copy .env.example .env

# 4. Copy the yellow_tripdata_2024-0X.parquet files into the data/ folder, then run
python -m nyc_taxi.pipeline
```

Output is written to `output/`:

| File | Content |
|------|---------|
| `silver_yellow_trips.parquet` | Cleaned trips with derived columns |
| `gold/daily_summary.parquet` | Trips, revenue, average distance and tip per day |
| `gold/hourly_demand.parquet` | Trips and average fare per hour and weekday |
| `gold/top_pickup_zones.parquet` | Trips and revenue per pickup zone |
| `cleaning_summary.csv` | Bronze, Silver and removed row counts |

> **Tip:** set `NYC_ROW_LIMIT_PER_FILE=200000` for a quick run on a laptop. Processing all six months needs several GB of RAM.

---

## 9. Testing with pytest

Tests use small, hand-built DataFrames so each one checks exactly one behaviour. Configuration lives in `pyproject.toml` (`testpaths`, `pythonpath`), so no extra setup is needed.

```powershell
python -m pytest -v
```

| # | Test | Behaviour verified |
|---|------|--------------------|
| 1 | `test_clean_trips_removes_invalid_rows` | Each rule (distance, fare, passengers, date range, dropoff-before-pickup, null pickup) removes only the bad row |
| 2 | `test_clean_trips_drops_duplicates` | Identical rows collapse into one |
| 3 | `test_add_derived_columns` | A 10-mile, 30-minute trip gives 30 min, 20 mph, Friday, hour 8, month 3 |
| 4 | `test_daily_summary_counts_and_revenue` | Two trips on one day give `trips = 2` and summed revenue |
| 5 | `test_top_pickup_zones_is_sorted_busiest_first` | Zones are ranked by trip count |
| 6 | `test_settings_defaults` | Defaults are used when no environment variable is set |
| 7 | `test_settings_read_environment_variables` | Environment variables override defaults and are converted to the right type |

**Execution result**

```text
platform win32 -- Python 3.12.1, pytest-9.2.0, pluggy-1.7.0
rootdir: week4-code-design
configfile: pyproject.toml
testpaths: tests
collected 7 items

tests/test_aggregates.py::test_daily_summary_counts_and_revenue PASSED           [ 14%]
tests/test_aggregates.py::test_top_pickup_zones_is_sorted_busiest_first PASSED   [ 28%]
tests/test_cleaning.py::test_clean_trips_removes_invalid_rows PASSED             [ 42%]
tests/test_cleaning.py::test_clean_trips_drops_duplicates PASSED                 [ 57%]
tests/test_config.py::test_settings_defaults PASSED                              [ 71%]
tests/test_config.py::test_settings_read_environment_variables PASSED            [ 85%]
tests/test_transforms.py::test_add_derived_columns PASSED                        [100%]

================================ 7 passed in 0.19s ================================
```

<!-- Add screenshot: ![pytest](screenshots/pytest_passed.png) -->

---

## 10. Linting with ruff

Ruff is configured in `pyproject.toml` with a line length of 100 and the following rule sets:

| Code | Rule set | Purpose |
|------|----------|---------|
| `E`, `W` | pycodestyle | Style errors and warnings |
| `F` | Pyflakes | Unused imports and variables, undefined names |
| `I` | isort | Consistent import ordering |
| `UP` | pyupgrade | Modern Python syntax |
| `B` | flake8-bugbear | Likely bugs and bad patterns |
| `N` | pep8-naming | Naming conventions |
| `SIM` | flake8-simplify | Simpler code constructs |
| `ANN` | flake8-annotations | **Requires type hints on every function** |

```powershell
ruff check .      # find problems
ruff format .     # auto-format the code
```

**Execution result** (ruff 0.17.6)

```text
(.venv) PS> ruff check .
All checks passed!
(.venv) PS> ruff format .
15 files left unchanged
```

<!-- Add screenshot: ![ruff](screenshots/ruff_passed.png) -->

---

## 11. Type Hints

Every function declares its parameter and return types, and the `ANN` ruff rules fail the check if one is missing.

```python
def clean_trips(df: pd.DataFrame, settings: Settings) -> pd.DataFrame:
    """Return a cleaned copy of `df` (duplicates, nulls and invalid rows removed)."""
```

Benefits: the editor can autocomplete and warn about wrong argument types, and the code documents itself.

---

## 12. Pipeline Run and Results

The pipeline was run on the January–March 2024 files, reading the first 200,000 rows of each file (`NYC_ROW_LIMIT_PER_FILE=200000`).

| File | Rows read | Rows kept after cleaning |
|------|----------:|-------------------------:|
| `yellow_tripdata_2024-01.parquet` | 200,000 | 191,280 |
| `yellow_tripdata_2024-02.parquet` | 200,000 | 192,610 |
| `yellow_tripdata_2024-03.parquet` | 200,000 | 191,750 |
| **Total** | **600,000** | **575,640** |

| Metric | Rows |
|--------|-----:|
| Bronze (raw) | 600,000 |
| Silver (clean) | 575,640 |
| Removed | 24,360 (4.1%) |

**Validation:** the daily trip counts match the Databricks Gold `daily_summary` table from Week 2 (for example, 67,124 trips on 2024-01-01), which confirms that the refactor preserves the original logic.

---

## 13. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Found 0 input file(s) in data` followed by `Pipeline failed` | No Parquet files in `data/` | Copy the `yellow_tripdata_2024-0X.parquet` files into `data/` and run again. The error message is the intended graceful failure. |
| Results differ from the defaults | A setting from an earlier command is still active in the PowerShell session | Reset it, e.g. `Remove-Item Env:NYC_MAX_DISTANCE`, or open a new terminal |
| `.venv\Scripts\activate` is blocked | PowerShell execution policy | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once |
| Out-of-memory error | Too many rows loaded at once | Lower `NYC_ROW_LIMIT_PER_FILE` |

---

## 14. Key Learnings

- Splitting code into small, single-purpose modules makes it testable and reusable.
- Keeping settings outside the code lets the same package run with different rules without edits.
- Unit tests on tiny hand-made data catch rule mistakes quickly and protect against regressions.
- Ruff and type hints enforce a consistent style and catch errors before the code runs.
- Logging and custom exceptions make failures easy to understand and debug.

---

## 15. Author

**Akanksha Muthe**
Celebal Technologies – CLE Learning Journey
GitHub: _add your profile link_

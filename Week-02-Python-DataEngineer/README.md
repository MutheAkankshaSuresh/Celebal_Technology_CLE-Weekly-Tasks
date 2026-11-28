# WEEK - 2 
# NYC Taxi Data Engineering Pipeline on Databricks

![Databricks](https://img.shields.io/badge/Platform-Databricks-FF3621?logo=databricks&logoColor=white)
![PySpark](https://img.shields.io/badge/Engine-PySpark-E25A1C?logo=apachespark&logoColor=white)
![Delta Lake](https://img.shields.io/badge/Storage-Delta%20Lake-00ADD8)
![SQL](https://img.shields.io/badge/Language-SQL%20%7C%20Python-blue)
![Status](https://img.shields.io/badge/Status-Completed-success)

> **Celebal Technologies – CLE Learning Roadmap | Week 2: Python for Data Engineers**
> An end-to-end batch pipeline that ingests six months of NYC Yellow Taxi trip data, cleans it, models it using the **Medallion (Bronze → Silver → Gold) architecture**, benchmarks table layouts, and serves the results through a dashboard.

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Tech Stack](#3-tech-stack)
4. [Repository Structure](#4-repository-structure)
5. [Dataset](#5-dataset)
6. [Pipeline Stages](#6-pipeline-stages)
7. [Data Cleaning Rules](#7-data-cleaning-rules)
8. [Gold Layer Tables](#8-gold-layer-tables)
9. [Performance Benchmark](#9-performance-benchmark)
10. [Dashboard and Insights](#10-dashboard-and-insights)
11. [Job Orchestration](#11-job-orchestration)
12. [How to Run](#12-how-to-run)
13. [Key Learnings](#13-key-learnings)
14. [Author](#14-author)

---

## 1. Project Overview

The goal of this project is to build a reliable, repeatable data pipeline using Python (PySpark) and SQL on Databricks.

| Objective | How it is addressed |
|-----------|---------------------|
| Ingest data in multiple files | Six monthly Parquet files (Jan–Jun 2024) are read from a Unity Catalog Volume |
| Clean nulls, dates and duplicates | Rule-based cleaning in the Silver layer (see [Section 7](#7-data-cleaning-rules)) |
| Save data in an efficient format | Delta tables (Parquet-based) at every layer |
| Build reusable, automated code | Modular notebooks orchestrated by a Databricks Workflow job |
| Analyse and visualise | Gold summary tables and a dashboard |
| Optimise performance | Benchmark of baseline, partitioned, clustered and Z-ordered tables |

---

## 2. Architecture

```mermaid
flowchart LR
    A[Raw Parquet files<br/>Jan-Jun 2024] --> B[(Bronze<br/>yellow_trips)]
    B --> C[(Silver<br/>cleaned and enriched)]
    C --> D[(Gold<br/>daily_summary<br/>hourly_demand<br/>top_pickup_zones)]
    C --> E[Benchmark<br/>4 table layouts]
    D --> F[Dashboard]
```

| Layer | Schema | Purpose |
|-------|--------|---------|
| Landing | `workspace.raw.landing` (Volume) | Raw monthly Parquet files, untouched |
| Bronze | `workspace.bronze` | Raw data with fixed data types and audit columns |
| Silver | `workspace.silver` | Cleaned, validated and enriched trips |
| Gold | `workspace.gold` | Aggregated, analysis-ready tables |

---

## 3. Tech Stack

- **Platform:** Databricks (Unity Catalog, Workflows, SQL Dashboards)
- **Languages:** Python (PySpark), SQL
- **Storage format:** Delta Lake (Parquet)
- **Tools:** VS Code, Git, GitHub

---

## 4. Repository Structure

```
Week-02-Python-DataEngineer/
├── Job/
│   └── nyc_taxi_pipeline_job.json    # Databricks Workflow definition
├── Notebooks/
│   ├── 02_bronze.py                  # Raw files -> Bronze table
│   ├── 03_silver_gold.py             # Cleaning + Silver + Gold tables
│   └── 04_benchmark.py               # Table layout performance benchmark
├── dashboard/
│   └── 05_dashboard_queries (1).csv  # Exported result: trips per day
├── sql/
│   ├── data_profiling.sql            # Data quality profiling queries
│   ├── table_variants.sql            # Baseline / partitioned / clustered / Z-order DDL
│   ├── benchmark_queries.sql         # Queries used for benchmarking
│   └── 05_dashboard_queries.sql      # Queries powering the dashboard
└── README.md
```

---

## 5. Dataset

- **Source:** [NYC Taxi & Limousine Commission (TLC) Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- **Type:** Yellow Taxi trip records
- **Period:** January – June 2024 (six monthly Parquet files)
- **Columns used:** `VendorID`, pickup/dropoff timestamps, `passenger_count`, `trip_distance`, `RatecodeID`, `PULocationID`, `DOLocationID`, `payment_type`, `fare_amount`, `tip_amount`, `tolls_amount`, `total_amount`

> The raw files are not stored in this repository because of their size. Download them from the TLC link above.

---

## 6. Pipeline Stages

### Bronze – `Notebooks/02_bronze.py`
- Reads all Parquet files from `/Volumes/workspace/raw/landing/`.
- Selects the required columns and casts them to proper data types (`int`, `double`, `timestamp`).
- Adds audit columns: `source_file` and `ingested_at`.
- Writes to the Delta table `workspace.bronze.yellow_trips` (first file overwrites, remaining files append).
- No records are removed at this stage; Bronze is the raw record of truth.

### Silver and Gold – `Notebooks/03_silver_gold.py`
- Reads Bronze, applies the cleaning rules, and derives new columns.
- Writes the cleaned data to `workspace.silver.yellow_trips`.
- Prints Bronze, Silver and removed record counts for validation.
- Builds three Gold summary tables.

**Derived columns:** `trip_duration_minutes`, `avg_speed`, `pickup_date`, `pickup_hour`, `pickup_month`, `day_of_week`.

### Benchmark – `Notebooks/04_benchmark.py`
- Described in [Section 9](#9-performance-benchmark).

---

## 7. Data Cleaning Rules

| Category | Rule | Reason |
|----------|------|--------|
| Duplicates | `dropDuplicates()` | Remove repeated records |
| Nulls | Pickup and dropoff timestamps must not be null | Required for any time analysis |
| Date range | Pickup between `2024-01-01` and `2024-06-30` | Remove stray out-of-period records |
| Time logic | Dropoff must be after pickup | Remove impossible trips |
| Distance | `0.1 ≤ trip_distance ≤ 100` miles | Remove zero-distance and extreme outliers |
| Fare | `fare_amount > 0` and `total_amount > 0` | Remove refunds, voids and invalid amounts |
| Passengers | `1 ≤ passenger_count ≤ 6` | Remove invalid passenger counts |

**Cleaning results**

| Metric | Records |
|--------|---------|
| Bronze records | _fill from `03_silver_gold` output_ |
| Silver records | 17,617,384 (total of the daily summary) |
| Removed records | _fill from `03_silver_gold` output_ |

---

## 8. Gold Layer Tables

| Table | Grain | Key measures |
|-------|-------|--------------|
| `workspace.gold.daily_summary` | One row per day | trips, revenue, average distance, average tip |
| `workspace.gold.hourly_demand` | Hour of day x day of week | trips, average fare |
| `workspace.gold.top_pickup_zones` | One row per pickup zone | trips, revenue |

---

## 9. Performance Benchmark

`04_benchmark.py` creates four copies of the Silver table with different physical layouts and compares query speed.

| Variant | Technique |
|---------|-----------|
| `trips_baseline` | Plain Delta table (no optimisation) |
| `trips_partitioned` | `PARTITIONED BY (pickup_month)` |
| `trips_clustered` | Liquid clustering: `CLUSTER BY (pickup_date, PULocationID)` |
| `trips_zorder` | `OPTIMIZE ... ZORDER BY (pickup_date, PULocationID)` |

**Queries tested (each run 3 times; minimum and median time recorded)**

| ID | Query |
|----|-------|
| Q1 | Trip count by month |
| Q2 | Count and average fare for a single day |
| Q3 | Top 10 pickup zones |
| Q4 | Average tip by hour (credit card payments) |
| Q5 | Long trips (> 30 miles) in February |

Results are saved to `workspace.gold.benchmark_results`.

**Findings:** _add 2–3 lines on which layout was fastest for which query, based on your benchmark results._

---

## 10. Dashboard and Insights

`sql/05_dashboard_queries.sql` powers four dashboard views: trips per day, revenue per day, hourly demand, and top 10 pickup zones.

**Trips per month (cleaned data)**

| Month | Trips |
|-------|------:|
| January | 2,716,893 |
| February | 2,712,941 |
| March | 3,027,687 |
| April | 2,979,363 |
| May | 3,183,209 |
| June | 2,997,291 |
| **Total** | **17,617,384** |

**Highlights**
- Busiest day: **16 May 2024** with 120,376 trips.
- Quietest day: **27 May 2024** with 61,557 trips (Memorial Day).
- Demand grows from winter into spring, peaking in May.

<!-- Add dashboard screenshots here: ![Dashboard](dashboard/dashboard.png) -->

---

## 11. Job Orchestration

`Job/nyc_taxi_pipeline_job.json` defines the Databricks Workflow **NYC_Taxi_Pipeline**. Tasks run in sequence and each starts only if the previous one succeeded (`ALL_SUCCESS`):

```
ingest  ->  bronze  ->  silver_gold  ->  benchmark
```

Before importing the job, replace the notebook paths with your own workspace paths.

---

## 12. How to Run

1. **Prepare data:** create the volume `workspace.raw.landing` in Databricks and upload the six `yellow_tripdata_2024-0X.parquet` files.
2. **Import notebooks:** upload the files in `Notebooks/` to your Databricks workspace.
3. **Run in order:** `02_bronze` → `03_silver_gold` → `04_benchmark`, or create the workflow from `Job/nyc_taxi_pipeline_job.json`.
4. **Build the dashboard:** run `sql/05_dashboard_queries.sql` and add each result as a visualisation.

---

## 13. Key Learnings

- Designing a **Medallion architecture** and the role of each layer.
- Cleaning real-world data with PySpark: duplicates, nulls, invalid dates and outliers.
- Using Delta Lake tables and Unity Catalog schemas.
- Comparing **partitioning, liquid clustering and Z-ordering** for query performance.
- Orchestrating multi-step pipelines with Databricks Workflows.
- Turning curated Gold tables into dashboard-ready insights.

---

## 14. Author

**Akanksha Muthe**
Celebal Technologies – CLE Learning Journey
GitHub: _add your profile link_

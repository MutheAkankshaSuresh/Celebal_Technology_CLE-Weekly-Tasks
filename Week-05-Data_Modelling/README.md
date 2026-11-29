# Week 5 – Data Modelling
### Star Schema with an SCD Type 2 Dimension (NYC Taxi Data Warehouse)

![MySQL](https://img.shields.io/badge/Database-MySQL%208-4479A1?logo=mysql&logoColor=white)
![Model](https://img.shields.io/badge/Model-Star%20Schema-orange)
![SCD](https://img.shields.io/badge/SCD-Type%201%20%26%202-blueviolet)
![draw.io](https://img.shields.io/badge/Diagram-draw.io-F08705?logo=diagramsdotnet&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success)

> **Celebal Technologies – CLE Learning Roadmap | Week 5**
> The Week 1 NYC Taxi tables (a normalised, OLTP-style source) are remodelled into a **dimensional data warehouse** in MySQL: one fact table, three dimensions, SCD Type 2 history on the zone dimension, validation checks and business queries.

---

## Table of Contents
1. [Task Checklist](#1-task-checklist)
2. [Key Concepts](#2-key-concepts)
3. [The Star Schema](#3-the-star-schema)
4. [SCD Type 2 on the Zone Dimension](#4-scd-type-2-on-the-zone-dimension)
5. [Project Structure](#5-project-structure)
6. [How to Run](#6-how-to-run)
7. [Validation Checks](#7-validation-checks)
8. [Business Queries](#8-business-queries)
9. [Normalised vs Dimensional Model (5 lines)](#9-normalised-vs-dimensional-model-5-lines)
10. [Results](#10-results)
11. [Troubleshooting](#11-troubleshooting)
12. [Key Learnings](#12-key-learnings)
13. [Author](#13-author)

---

## 1. Task Checklist

| Task | Requirement | Status | Where |
|------|-------------|:------:|-------|
| 5.1 | Design a star schema: 1 fact (trips), 3 dimensions | ✅ | `docs/star_schema.drawio`, [Section 3](#3-the-star-schema) |
| 5.2 | Build it in MySQL with SQL | ✅ | `sql/01_create_schema.sql` → `sql/05_load_fact.sql` |
| 5.3 | Implement SCD Type 2 on the zone dimension | ✅ | `sql/03_scd2_procedure.sql`, `sql/04_scd_demo.sql` |
| 5.4 | Write 5 lines: normalised vs dimensional model | ✅ | `docs/normalised_vs_dimensional.md`, [Section 9](#9-normalised-vs-dimensional-model-5-lines) |

**Deliverable:** a star schema with an SCD Type 2 dimension.

---

## 2. Key Concepts

### OLTP vs OLAP

| | **OLTP** (source system) | **OLAP** (data warehouse) |
|---|---|---|
| Purpose | Run the business: record each transaction | Analyse the business: reports and dashboards |
| Operations | Many small inserts / updates | Large reads and aggregations |
| Model | Normalised (3NF), many tables | Dimensional (star schema), few wide tables |
| History | Usually current state only | Full history is kept |
| Example here | Week 1 `nyc_taxi.trips`, `taxi_zones`, `payment_types` | `nyc_taxi_dw.fact_trips` + dimensions |

### Normalisation
Splitting data into separate tables so each fact is stored once (for example, zone names live only in `taxi_zones`, and `trips` stores just the zone id). This avoids duplication and update errors.

### Facts vs Dimensions

| | **Fact table** | **Dimension table** |
|---|---|---|
| Holds | Numeric measurements of events | Descriptive context (who, where, when, how) |
| Size | Very large (millions of rows) | Small to medium |
| Example | `fact_trips`: fare, tip, distance, total | `dim_date`, `dim_zone`, `dim_payment_type` |
| Keys | Foreign keys to every dimension | One surrogate primary key each |

### Slowly Changing Dimensions (SCD)

| Type | What happens when an attribute changes | History kept? | Used here for |
|------|----------------------------------------|:-------------:|---------------|
| Type 1 | The old value is **overwritten** | ❌ | `dim_payment_type` |
| Type 2 | The old row is **closed** and a **new row** is added | ✅ | `dim_zone` |

---

## 3. The Star Schema

**Grain of the fact table:** one row per taxi trip.

```mermaid
erDiagram
    dim_date ||--o{ fact_trips : "pickup_date_key"
    dim_zone ||--o{ fact_trips : "pickup_zone_key"
    dim_zone ||--o{ fact_trips : "dropoff_zone_key"
    dim_payment_type ||--o{ fact_trips : "payment_type_key"

    fact_trips {
        bigint trip_key PK
        int pickup_date_key FK
        int pickup_zone_key FK
        int dropoff_zone_key FK
        smallint payment_type_key FK
        tinyint pickup_hour
        datetime pickup_datetime
        datetime dropoff_datetime
        tinyint passenger_count
        decimal trip_distance
        decimal trip_duration_minutes
        decimal fare_amount
        decimal tip_amount
        decimal tolls_amount
        decimal total_amount
    }
    dim_date {
        int date_key PK
        date full_date
        smallint calendar_year
        tinyint calendar_quarter
        tinyint month_number
        varchar month_name
        tinyint day_of_week
        varchar day_name
        tinyint is_weekend
    }
    dim_zone {
        int zone_key PK
        smallint location_id "business key"
        varchar borough
        varchar zone_name
        varchar service_zone
        date effective_from
        date effective_to
        tinyint is_current
    }
    dim_payment_type {
        smallint payment_type_key PK
        varchar payment_description
        timestamp updated_at
    }
```

The editable draw.io version is in [`docs/star_schema.drawio`](docs/star_schema.drawio) (page 1: star schema, page 2: SCD Type 2 example).

| Table | Role | Rows | Notes |
|-------|------|-----:|-------|
| `fact_trips` | Fact | depends on loaded data | Measures: distance, duration, fare, tip, tolls, total |
| `dim_date` | Dimension | 366 | Every day of 2024, key format `YYYYMMDD` |
| `dim_zone` | Dimension (**SCD2**) | 266 (+1 per change) | Role-playing: used for **pickup** and **dropoff** zone |
| `dim_payment_type` | Dimension (SCD1) | 8 | Codes 0–6 plus an `Unknown` member |

**Design decisions**
- **Surrogate keys** (`zone_key`) are used instead of source ids, because one zone can have several versions.
- **Unknown members** (key `-1`) mean that a trip with a missing or invalid code is still loaded instead of being lost.
- **`pickup_hour`** is a degenerate dimension: a simple attribute kept directly in the fact.
- **One data-quality view** (`vw_clean_source_trips`) holds the cleaning rules once (DRY); the load and the checks both use it. The rules match Weeks 2 and 4: positive fare and total, distance 0.1–100 miles, 1–6 passengers, dropoff after pickup.

---

## 4. SCD Type 2 on the Zone Dimension

Each zone version is valid for the period `effective_from <= date < effective_to`. The current version has `effective_to = 9999-12-31` and `is_current = 1`.

**Simulated business changes for zone 237 (Upper East Side South)**

| zone_key | zone_name | service_zone | effective_from | effective_to | is_current |
|---------:|-----------|--------------|----------------|--------------|:----------:|
| 237 | Upper East Side South | Yellow Zone | 1900-01-01 | 2024-02-01 | 0 |
| *new* | Upper East Side South (Renamed) | Yellow Zone | 2024-02-01 | 2024-03-01 | 0 |
| *new* | Upper East Side South (Renamed) | Boro Zone | 2024-03-01 | 9999-12-31 | 1 |

(Surrogate keys of new versions can skip numbers, for example 512 and 513. This is normal and harmless.)

`sp_scd2_update_zone(location_id, borough, zone_name, service_zone, effective_date)` does the work:
1. Finds the current version of the zone.
2. If nothing changed, it does nothing, so no duplicate versions are created.
3. If something changed, it closes the old row (`effective_to`, `is_current = 0`) and inserts a new row, inside a transaction.
4. It rejects unknown zones and effective dates that are not after the current version start.

**How the fact table uses the history:** when loading, each trip is joined to the zone version valid on the trip date:

```sql
LEFT JOIN dim_zone pz
       ON pz.location_id = t.pu_location_id
      AND DATE(t.pickup_datetime) >= pz.effective_from
      AND DATE(t.pickup_datetime) <  pz.effective_to
```

Result: January trips point to the old version, February trips to the renamed version, March trips to the re-classified version. Query Q4 proves this.

**SCD Type 1 demo (`dim_payment_type`):** the label for code 0 is overwritten from `Flex fare` to `Flex Fare (Dynamic Pricing)`. Same key, no new row, old label lost.

---

## 5. Project Structure

```
week5-data-modelling/
├── README.md
├── docs/
│   ├── star_schema.drawio              # draw.io diagram (2 pages)
│   └── normalised_vs_dimensional.md    # the 5-line comparison
├── sql/
│   ├── 01_create_schema.sql            # database, 3 dimensions, 1 fact, keys
│   ├── 02_load_dimensions.sql          # dim_date, dim_payment_type, dim_zone (v1)
│   ├── 03_scd2_procedure.sql           # sp_scd2_update_zone
│   ├── 04_scd_demo.sql                 # SCD Type 2 and Type 1 demonstrations
│   ├── 05_load_fact.sql                # cleaning view + fact load
│   ├── 06_data_checks.sql              # reconciliation and integrity checks
│   └── 07_analytics_queries.sql        # 7 business queries
├── scripts/
│   └── run_all.ps1                     # runs all SQL files in order (Windows)
└── screenshots/                        # your evidence images
```

---

## 6. How to Run

**Prerequisites**
- MySQL 8 and the `mysql` command-line client (or MySQL Workbench).
- The **Week 1 database `nyc_taxi`** loaded with `trips`, `taxi_zones` and `payment_types`. This project reads from it.

**Option A – one command (Windows PowerShell)**
```powershell
cd week5-data-modelling
.\scripts\run_all.ps1
```
You enter the MySQL password once; the script runs files `01` to `07` in order and stops at the first error.
If `mysql` is not recognised, run first:
```powershell
$env:Path += ";C:\Program Files\MySQL\MySQL Server 8.0\bin"
```
If scripts are blocked: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

**Option B – one file at a time (best for screenshots)**
```powershell
mysql -u root -p --table -e "source sql/01_create_schema.sql"
mysql -u root -p --table -e "source sql/02_load_dimensions.sql"
mysql -u root -p --table -e "source sql/03_scd2_procedure.sql"
mysql -u root -p --table -e "source sql/04_scd_demo.sql"
mysql -u root -p --table -e "source sql/05_load_fact.sql"
mysql -u root -p --table -e "source sql/06_data_checks.sql"
mysql -u root -p --table -e "source sql/07_analytics_queries.sql"
```
> PowerShell does not support `mysql < file.sql`, so `-e "source ..."` is used instead.

**Option C – MySQL Workbench:** open each file and run it in order (Workbench understands `DELIMITER`).

**Important order:** the SCD2 changes (`04`) are applied **before** the fact load (`05`) so every trip is linked to the correct zone version. Run the demo once; to repeat everything, start again from `01`.

**Draw.io:** open `docs/star_schema.drawio` at [app.diagrams.net](https://app.diagrams.net) (File → Open from → Device) or with the VS Code *Draw.io Integration* extension. Export a PNG (File → Export as → PNG) into `screenshots/star_schema.png`.

---

## 7. Validation Checks

`sql/06_data_checks.sql` proves the warehouse is correct:

| # | Check | Healthy result |
|---|-------|----------------|
| 1 | Fact rows vs clean source rows | difference = 0 |
| 2 | Total revenue, fact vs source | identical |
| 3 | Orphan keys (date, zones, payment) | all 0 |
| 4 | Zones without exactly one current version | 0 |
| 5 | Overlapping version periods | 0 |
| 6 | Facts using the Unknown member | normally 0 |

---

## 8. Business Queries

`sql/07_analytics_queries.sql`

| Query | Question | Technique |
|-------|----------|-----------|
| Q1 | Monthly revenue by pickup borough | fact + 2 dimensions, `GROUP BY` |
| Q2 | Weekday vs weekend behaviour | `dim_date.is_weekend` |
| Q3 | Top 10 pickup zones with current names | SCD2 current-version join |
| Q4 | **SCD2 proof:** trips per zone version | version date ranges |
| Q5 | Payment mix with % of total | window function |
| Q6 | Peak pickup hour per borough | CTE + `ROW_NUMBER` |
| Q7 | Same question on the normalised source and on the star schema | model comparison (both return identical numbers) |

---

## 9. Normalised vs Dimensional Model (5 lines)

1. A **normalised (3NF) model** splits data into many small tables so each fact is stored once, which removes duplication and keeps inserts and updates safe for OLTP systems.
2. A **dimensional (star) model** groups data into one central fact table with measures and a few wide dimension tables with descriptive attributes, which is built for reading and analysis in OLAP systems.
3. Answering a business question on a normalised model needs many joins and repeated logic, while on a star schema it is one fact joined to a few dimensions with simple `GROUP BY` queries that run faster.
4. Normalisation saves storage and protects data integrity but is harder for analysts to understand, whereas dimensional modelling deliberately repeats some text (denormalises) to gain speed and readability.
5. In this project the Week 1 tables (`trips`, `taxi_zones`, `payment_types`) are the normalised source, and `fact_trips` with `dim_date`, `dim_zone` (SCD Type 2) and `dim_payment_type` is the star schema built from it.

---

## 10. Results

Fill in from your own run.

| Item | Expected | Your result |
|------|----------|-------------|
| `dim_date` rows | 366 | |
| `dim_payment_type` rows | 8 | |
| `dim_zone` rows after initial load | 266 | |
| `dim_zone` rows after SCD2 demo | 268 | |
| `fact_trips` rows | clean source rows | |
| Check 1 difference | 0 | |
| Zone 237 versions in Q4 | 3 | |

**Screenshots to add** (folder `screenshots/`): `star_schema.png`, dimension row counts, SCD2 before/after, data checks, Q4 result.

<!-- ![Star schema](screenshots/star_schema.png) -->

> **Note on data coverage:** the Week 1 loader reads the first rows of each monthly file, so the data may cover only the first days of each month. The SCD2 versions still line up, because the changes start on 1 February and 1 March. If you loaded only some months, a version may show no trips; check coverage with `SELECT MIN(pickup_datetime), MAX(pickup_datetime) FROM nyc_taxi.trips;`.

---

## 11. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `The '<' operator is reserved` | PowerShell does not support input redirection | Use `-e "source file.sql"` or `run_all.ps1` |
| `mysql` is not recognised | MySQL `bin` folder not in PATH | `$env:Path += ";C:\Program Files\MySQL\MySQL Server 8.0\bin"` |
| `Table 'nyc_taxi.trips' doesn't exist` | Week 1 data is not loaded | Complete Week 1 first |
| `Unknown database 'nyc_taxi'` | Week 1 database has a different name | Replace `nyc_taxi.` in `02_load_dimensions.sql`, `05_load_fact.sql`, `07_analytics_queries.sql` |
| Error at `DELIMITER` | The client or editor does not support it | Use the `mysql` client or MySQL Workbench |
| `SCD2: effective date must be after...` | The demo was run twice | Start again from `01_create_schema.sql` |

---

## 12. Key Learnings

- OLTP and OLAP serve different purposes, so they use different models.
- A star schema separates measurable **facts** from descriptive **dimensions** and is simple to query.
- A **role-playing dimension** (`dim_zone`) can be reused for pickup and dropoff.
- **SCD Type 2** keeps history with surrogate keys and validity dates; **Type 1** overwrites without history.
- Loading facts with a **date-range join** links each event to the dimension version valid at that time.
- **Reconciliation checks** (row counts, revenue totals, orphan keys) prove that a warehouse load is correct.

---

## 13. Author

**Akanksha Muthe**
Celebal Technologies – CLE Learning Journey
GitHub: _add your profile link_

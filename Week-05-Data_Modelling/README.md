# Week 5 – Data Modelling
### Star Schema with an SCD Type 2 Dimension (NYC Taxi Data Warehouse)

![MySQL](https://img.shields.io/badge/Database-MySQL-4479A1?logo=mysql&logoColor=white)
![Model](https://img.shields.io/badge/Model-Star%20Schema-orange)
![SCD](https://img.shields.io/badge/SCD-Type%201%20%26%202-blueviolet)
![Rows](https://img.shields.io/badge/Fact%20rows-1.44M-informational)
![Checks](https://img.shields.io/badge/Validation-all%20checks%20passed-success)
![Status](https://img.shields.io/badge/Status-Completed-success)

> **Celebal Technologies – CLE Learning Roadmap | Week 5**
> The Week 1 NYC Taxi tables (a normalised, OLTP-style source) were remodelled into a **dimensional data warehouse** in MySQL: one fact table, three dimensions, SCD Type 2 history on the zone dimension, reconciliation checks and business queries. All scripts ran successfully and every validation check passed.

---

## Table of Contents
1. [Task Checklist](#1-task-checklist)
2. [Key Concepts](#2-key-concepts)
3. [The Star Schema](#3-the-star-schema)
4. [SCD Type 2 on the Zone Dimension](#4-scd-type-2-on-the-zone-dimension)
5. [Project Structure](#5-project-structure)
6. [How to Run](#6-how-to-run)
7. [Execution Results](#7-execution-results)
8. [Business Insights](#8-business-insights)
9. [Normalised vs Dimensional Model (5 lines)](#9-normalised-vs-dimensional-model-5-lines)
10. [Troubleshooting](#10-troubleshooting)
11. [Key Learnings](#11-key-learnings)
12. [Author](#12-author)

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
| Operations | Many small inserts and updates | Large reads and aggregations |
| Model | Normalised (3NF), many tables | Dimensional (star schema), few wide tables |
| History | Usually current state only | Full history is kept |
| In this project | Week 1 `nyc_taxi.trips`, `taxi_zones`, `payment_types` | `nyc_taxi_dw.fact_trips` and its dimensions |

### Normalisation
Splitting data into separate tables so that each fact is stored once. For example, zone names live only in `taxi_zones`, and `trips` stores just the zone id. This avoids duplication and update errors.

### Facts vs Dimensions

| | **Fact table** | **Dimension table** |
|---|---|---|
| Holds | Numeric measurements of events | Descriptive context (when, where, how) |
| Size | Very large (millions of rows) | Small to medium |
| Example | `fact_trips`: fare, tip, distance, total | `dim_date`, `dim_zone`, `dim_payment_type` |
| Keys | Foreign keys to every dimension | One surrogate primary key each |

### Slowly Changing Dimensions (SCD)

| Type | When an attribute changes | History kept | Used here for |
|------|---------------------------|:------------:|---------------|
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

The editable draw.io diagram is in [`docs/star_schema.drawio`](docs/star_schema.drawio) (page 1: star schema, page 2: SCD Type 2 example).

<!-- ![Star schema](screenshots/star_schema.png) -->

| Table | Role | Rows loaded | Notes |
|-------|------|------------:|-------|
| `fact_trips` | Fact | **1,440,519** | Measures: distance, duration, fare, tip, tolls, total |
| `dim_date` | Dimension | 366 | Every day of 2024, key format `YYYYMMDD` |
| `dim_zone` | Dimension (**SCD2**) | 266 (268 after the demo) | Role-playing: used for **pickup** and **dropoff** zone |
| `dim_payment_type` | Dimension (SCD1) | 8 | Codes 0–6 plus an `Unknown` member |

**Design decisions**
- **Surrogate keys** (`zone_key`) are used instead of source ids, because one zone can have several versions.
- **Unknown members** (key `-1`) allow a trip with a missing or invalid code to be loaded instead of lost.
- **`pickup_hour`** is a degenerate dimension: a simple attribute kept directly in the fact table.
- **One data-quality view** (`vw_clean_source_trips`) holds the cleaning rules once (DRY). The fact load and the checks both use it. The rules match Weeks 2 and 4: positive fare and total, distance 0.1–100 miles, 1–6 passengers, dropoff after pickup.

---

## 4. SCD Type 2 on the Zone Dimension

Each zone version is valid for the period `effective_from <= date < effective_to`. The current version has `effective_to = 9999-12-31` and `is_current = 1`.

**Simulated business changes for zone 237 (Upper East Side South)**

| zone_key | zone_name | service_zone | effective_from | effective_to | is_current |
|---------:|-----------|--------------|----------------|--------------|:----------:|
| 237 | Upper East Side South | Yellow Zone | 1900-01-01 | 2024-02-01 | 0 |
| 512 | Upper East Side South (Renamed) | Yellow Zone | 2024-02-01 | 2024-03-01 | 0 |
| 513 | Upper East Side South (Renamed) | Boro Zone | 2024-03-01 | 9999-12-31 | 1 |

(Surrogate keys of new versions can skip numbers, such as 512 and 513. This is normal for bulk inserts.)

The stored procedure `sp_scd2_update_zone(location_id, borough, zone_name, service_zone, effective_date)`:
1. Finds the current version of the zone.
2. Does nothing if no attribute changed, so duplicate versions are never created.
3. If something changed, closes the old row (`effective_to`, `is_current = 0`) and inserts a new row, inside a transaction.
4. Rejects unknown zones and effective dates that are not after the current version start.

**How the fact table uses the history:** each trip is joined to the zone version that was valid on the trip date:

```sql
LEFT JOIN dim_zone pz
       ON pz.location_id = t.pu_location_id
      AND DATE(t.pickup_datetime) >= pz.effective_from
      AND DATE(t.pickup_datetime) <  pz.effective_to
```

**SCD Type 1 demo (`dim_payment_type`):** the label for code 0 was overwritten from `Flex fare` to `Flex Fare (Dynamic Pricing)`. The key is the same, no new row was created, and the old label is gone. Only `updated_at` records the change.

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
└── screenshots/                        # evidence images
```

---

## 6. How to Run

**Prerequisites:** MySQL with the `mysql` command-line client, and the **Week 1 database `nyc_taxi`** loaded with `trips`, `taxi_zones` and `payment_types`.

**Option A – one command (Windows PowerShell)**
```powershell
cd week5-data-modelling
.\scripts\run_all.ps1
```
Enter the MySQL password once. The script runs files `01` to `07` in order and stops at the first error.

**Option B – one file at a time**
```powershell
mysql -u root -p --table -e "source sql/01_create_schema.sql"
mysql -u root -p --table -e "source sql/02_load_dimensions.sql"
mysql -u root -p --table -e "source sql/03_scd2_procedure.sql"
mysql -u root -p --table -e "source sql/04_scd_demo.sql"
mysql -u root -p --table -e "source sql/05_load_fact.sql"
mysql -u root -p --table -e "source sql/06_data_checks.sql"
mysql -u root -p --table -e "source sql/07_analytics_queries.sql"
```
> PowerShell does not support `mysql < file.sql`, so `-e "source ..."` is used.

**Order matters:** the SCD2 changes (`04`) are applied **before** the fact load (`05`), so each trip is linked to the zone version valid on its date. Run the demo once; to repeat, start again from `01`.

---

## 7. Execution Results

The full pipeline was executed with `run_all.ps1` and finished with *"All scripts finished successfully."*

**Source data coverage:** the Week 1 sample contains the first six days of January, February and March 2024 (1–6 of each month).

### 7.1 Dimension load (`02`)

| Dimension | Rows |
|-----------|-----:|
| `dim_date` | 366 |
| `dim_payment_type` | 8 |
| `dim_zone` | 266 |

### 7.2 SCD Type 2 and Type 1 demo (`04`)

| Step | Result |
|------|--------|
| Zone 237 before | 1 version (`Upper East Side South`, current) |
| Zone 237 after | **3 versions**; only the last one has `is_current = 1` |
| Repeated call with unchanged values | No new row created |
| Payment code 0 (SCD Type 1) | Label overwritten, no history kept |

### 7.3 Fact load (`05`)

| Metric | Value |
|--------|------:|
| Rows loaded into `fact_trips` | **1,440,519** |

### 7.4 Validation checks (`06`)

| # | Check | Result | Status |
|---|-------|--------|:------:|
| 1 | Clean source rows vs fact rows | 1,440,519 = 1,440,519 (difference **0**) | ✅ |
| 2 | Total revenue, source vs fact | 39,793,167.52 = 39,793,167.52 | ✅ |
| 3 | Orphan keys (date, pickup zone, dropoff zone, payment) | 0, 0, 0, 0 | ✅ |
| 4 | Zones without exactly one current version | 0 | ✅ |
| 5 | Overlapping version periods | 0 | ✅ |
| 6 | Facts using the Unknown member | 0, 0, 0 | ✅ |

### 7.5 Business queries (`07`)

**Q1 – Revenue by pickup borough (January shown)**

| Borough | Trips | Revenue |
|---------|------:|--------:|
| Manhattan | 422,918 | 9,718,449.41 |
| Queens | 50,857 | 3,714,319.30 |
| Brooklyn | 3,233 | 110,688.12 |
| Unknown | 1,822 | 55,921.23 |
| Bronx | 886 | 31,450.27 |

**Q2 – Weekday vs weekend**

| Day type | Trips | Avg fare | Avg distance (mi) | Avg tip |
|----------|------:|---------:|------------------:|--------:|
| Weekday | 1,000,964 | 19.00 | 3.44 | 3.51 |
| Weekend | 439,555 | 17.98 | 3.21 | 3.35 |

**Q3 – Top 5 pickup zones (current zone names)**

| Zone | Borough | Trips | Revenue |
|------|---------|------:|--------:|
| JFK Airport | Queens | 72,764 | 5,966,119.96 |
| Midtown Center | Manhattan | 66,808 | 1,615,297.11 |
| Upper East Side South (Renamed) | Manhattan | 65,696 | 1,296,436.45 |
| Upper East Side North | Manhattan | 63,941 | 1,296,102.16 |
| Penn Station/Madison Sq West | Manhattan | 52,628 | 1,279,600.39 |

**Q4 – SCD Type 2 proof: trips of zone 237 per version**

| zone_key | Zone name | Service zone | Valid from → to | Trips | First trip | Last trip |
|---------:|-----------|--------------|-----------------|------:|-----------|-----------|
| 237 | Upper East Side South | Yellow Zone | 1900-01-01 → 2024-02-01 | 20,469 | 2024-01-01 | 2024-01-06 |
| 512 | Upper East Side South (Renamed) | Yellow Zone | 2024-02-01 → 2024-03-01 | 22,421 | 2024-02-01 | 2024-02-06 |
| 513 | Upper East Side South (Renamed) | Boro Zone | 2024-03-01 → 9999-12-31 | 22,806 | 2024-03-01 | 2024-03-06 |

Each version contains only trips from its own period, and the three counts add up to **65,696**, the same total shown for this zone in Q3. This confirms the SCD Type 2 design works.

**Q5 – Payment mix**

| Payment | Trips | % of trips | Avg tip |
|---------|------:|-----------:|--------:|
| Credit card | 1,193,233 | 82.83 | 4.18 |
| Cash | 229,841 | 15.96 | 0.00 |
| Dispute | 12,165 | 0.84 | 0.03 |
| No charge | 5,280 | 0.37 | 0.01 |

**Q6 – Peak pickup hour per borough**

| Borough | Peak hour | Trips |
|---------|----------:|------:|
| Manhattan | 18 | 91,556 |
| Queens | 16 | 9,879 |
| Brooklyn | 8 | 778 |
| Bronx | 8 | 246 |

**Q7 – Same question on both models (revenue by borough and weekday)**
Both models return the same revenue figures. The difference is in data quality: the normalised source returns `NULL` as the borough for zones with a missing borough in the lookup file, while the star schema shows them as **`Unknown`**, because `02_load_dimensions.sql` replaces missing values when the dimension is built.

<!-- Add screenshots: ![Checks](screenshots/06_data_checks.png)  ![SCD2 proof](screenshots/q4_scd2_proof.png) -->

---

## 8. Business Insights

- **Manhattan dominates demand.** It has 422,918 of the January sample trips, followed by Queens with 50,857.
- **Queens earns far more per trip.** Its January revenue per trip is about 73, compared with about 23 in Manhattan. This is consistent with the high fares of airport trips: JFK Airport is the top pickup zone by revenue (5.97M).
- **Credit cards dominate payments (82.8%).** Cash trips show an average tip of 0.00 because cash tips are not recorded in this dataset, so tip analysis should use card payments only.
- **Weekdays have more trips and a slightly higher average fare** (19.00) than weekends (17.98).
- **Manhattan peaks at 18:00**, the evening rush hour.

---

## 9. Normalised vs Dimensional Model (5 lines)

1. A **normalised (3NF) model** splits data into many small tables so each fact is stored once, which removes duplication and keeps inserts and updates safe for OLTP systems.
2. A **dimensional (star) model** groups data into one central fact table with measures and a few wide dimension tables with descriptive attributes, which is built for reading and analysis in OLAP systems.
3. Answering a business question on a normalised model needs many joins and repeated logic, while on a star schema it is one fact joined to a few dimensions with simple `GROUP BY` queries that run faster.
4. Normalisation saves storage and protects data integrity but is harder for analysts to understand, whereas dimensional modelling deliberately repeats some text (denormalises) to gain speed and readability.
5. In this project the Week 1 tables (`trips`, `taxi_zones`, `payment_types`) are the normalised source, and `fact_trips` with `dim_date`, `dim_zone` (SCD Type 2) and `dim_payment_type` is the star schema built from it.

---

## 10. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `The '<' operator is reserved` | PowerShell does not support input redirection | Use `-e "source file.sql"` or `run_all.ps1` |
| `mysql` is not recognised | MySQL `bin` folder is not in PATH | `$env:Path += ";C:\Program Files\MySQL\MySQL Server 8.0\bin"` |
| `Table 'nyc_taxi.trips' doesn't exist` | Week 1 data is not loaded | Complete Week 1 first |
| `SCD2: effective date must be after...` | The demo was run twice | Start again from `01_create_schema.sql` |
| Script blocked by PowerShell | Execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |

---

## 11. Key Learnings

- OLTP and OLAP serve different purposes, so they use different models.
- A star schema separates measurable **facts** from descriptive **dimensions** and is simple to query.
- A **role-playing dimension** (`dim_zone`) can be reused for pickup and dropoff.
- **SCD Type 2** keeps history using surrogate keys and validity dates; **Type 1** overwrites without history.
- Loading facts with a **date-range join** links each event to the dimension version valid at that time.
- **Reconciliation checks** (row counts, revenue totals, orphan keys) prove that a warehouse load is correct.
- Dimension loading is also a chance to **clean data**, such as replacing missing boroughs with `Unknown`.

---

## 12. Author

**Akanksha Muthe**
Celebal Technologies – CLE Learning Journey
GitHub: _add your profile link_

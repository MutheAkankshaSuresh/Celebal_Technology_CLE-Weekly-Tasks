# Week 1 – SQL (NYC Taxi Analysis)

**Program:** Celebal Technologies CLE learning roadmap  **Tools:** VS Code, MySQL 8  
**Topics covered:** SELECT, filters, joins, GROUP BY, CTEs, window functions, query execution order  
**Deliverable:** 10+ SQL queries including window functions → **14 queries in this repo**

## Dataset
[NYC TLC Yellow Taxi Trip Records](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) (January–March 2024, 3 monthly files) plus the Taxi Zone Lookup table.

| Table | Rows | Description |
|-------|------|-------------|
| `trips` | ~1.5M (500k per month sample) | One row per taxi trip: times, distance, fare, tip, pickup/dropoff zone |
| `taxi_zones` | 265 | Zone id → borough and zone name |
| `payment_types` | 7 | Payment code → description |

## Project structure
```
week1-sql/
├── sql/
│   ├── 00_schema.sql          # database + tables
│   ├── 01_data_checks.sql     # verify the load
│   ├── 02_basic_queries.sql   # Q1–Q10 filters, joins, GROUP BY, CTEs
│   └── 03_window_queries.sql  # Q11–Q14 RANK, running total, top-N, LAG
├── scripts/load_data.py       # loads parquet + csv into MySQL
├── screenshots/               # proof of query results
├── data/                      # downloaded files (git-ignored)
└── requirements.txt
```

## How to run
1. Install **MySQL 8** and **VS Code** (with the *MySQL* / *SQLTools* extension).
2. Put into `data/` the files `yellow_tripdata_2024-01/02/03.parquet`, plus:
   - `taxi_zone_lookup.csv` – https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv
3. Create the tables:
   ```bash
   mysql -u root -p < sql/00_schema.sql
   ```
4. Create `.env` in the repo root from `.env.example` (put your MySQL password there).
5. Load the data:
   ```bash
   pip install -r requirements.txt
   python scripts/load_data.py --trips data/yellow_tripdata_2024-01.parquet data/yellow_tripdata_2024-02.parquet data/yellow_tripdata_2024-03.parquet --zones data/taxi_zone_lookup.csv
   ```
6. Verify, then run the queries:
   ```bash
   mysql -u root -p < sql/01_data_checks.sql
   mysql -u root -p < sql/02_basic_queries.sql
   mysql -u root -p < sql/03_window_queries.sql
   ```

## Task checklist
| Task | Requirement | Status | Where |
|------|-------------|--------|-------|
| 1.1.1 | Install MySQL + VS Code, load NYC Taxi data | ✅ | `scripts/load_data.py`, `sql/00_schema.sql` |
| 1.1.2 | 10 queries: filters, joins, GROUP BY, CTEs | ✅ | `sql/02_basic_queries.sql` |
| 1.1.3 | 3 window queries: rank, running total, top-N per group | ✅ | `sql/03_window_queries.sql` |

## Query index
| # | Business question | Concepts |
|---|-------------------|----------|
| Q1 | Which trips are long and expensive? | WHERE, AND |
| Q2 | Tipped trips in one week with 2–4 passengers | date range, IN |
| Q3 | Trips and revenue per payment method | LEFT JOIN, GROUP BY |
| Q4 | Top 10 busiest pickup zones | JOIN, GROUP BY, LIMIT |
| Q5 | Borough-to-borough trip flows | double JOIN |
| Q6 | Demand and tips by hour | HAVING |
| Q7 | Average tip % by borough | JOIN, derived metric |
| Q8 | Days with above-average revenue | chained CTEs |
| Q9 | Classify zones by trip length | CTE, CASE |
| Q10 | Airport share of trips by hour | CTE, conditional aggregation |
| Q11 | Rank zones by revenue and trips | RANK, DENSE_RANK |
| Q12 | Running total and 7-day rolling average | SUM() OVER, frames |
| Q13 | Top 3 zones per borough | ROW_NUMBER, PARTITION BY |
| Q14 | Day-over-day revenue change (bonus) | LAG |

## What I learned
- **SQL logical execution order:** `FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → window functions → ORDER BY → LIMIT`. This is why `WHERE` cannot use aliases or aggregates, while `HAVING` can filter groups.
- **WHERE vs HAVING:** WHERE filters rows before grouping; HAVING filters groups after aggregation.
- **Joins:** INNER JOIN keeps matches only; LEFT JOIN keeps all left rows. One lookup table can be joined twice (pickup and dropoff zone).
- **CTEs** make multi-step logic readable and can be chained instead of nesting subqueries.
- **Window functions** calculate across related rows without collapsing them: `RANK` vs `DENSE_RANK` vs `ROW_NUMBER`, running totals with `ROWS BETWEEN`, `LAG` for previous-row comparison.
- **Top-N per group** needs a window function inside a CTE, then a filter on its rank.
- **Real data is dirty:** zero distances, negative fares and out-of-range dates appear in the raw data, so queries filter them out explicitly.
- **Performance:** range filters on indexed date columns (`>= … AND < …`) are better than wrapping the column in `DATE()`.

## Sample output
Add screenshots of query results to `screenshots/` and link them here, e.g. `![Q4](screenshots/q4_top_zones.png)`.

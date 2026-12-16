# Celebal Retail Lakehouse: Medallion Architecture on Databricks

## Objective
Build an end-to-end Bronze → Silver → Gold pipeline on **Databricks Free Edition** using Unity Catalog, Volumes, serverless compute, SQL, Delta Lake and Git folders. Raw retail files (with deliberately dirty data) are ingested, cleaned and turned into business-ready tables.

## Architecture
```
CSV files ──> Volume (landing) ──> BRONZE (raw, as-is + audit cols)
                                      │  clean, cast, dedupe, validate
                                      ▼
                                   SILVER (customers, products, orders, orders_quarantine)
                                      │  join + aggregate
                                      ▼
                                    GOLD (daily_sales, monthly_sales_by_category,
                                          city_sales, top_products, customer_360)
```
Unity Catalog layout: `celebal_catalog` → schemas `bronze`, `silver`, `gold` → volume `bronze.landing`.

## Dataset (in /data)
- `customers.csv` (150 rows + 5 duplicates): messy names/cities, invalid emails
- `products.csv` (15 rows)
- `orders_batch1.csv` (~2000 rows) and `orders_batch2.csv` (~500 rows): duplicates, missing customers, orphan customers, unknown products, bad quantities and dates, mixed-case status

## How to run
1. Create a Databricks Free Edition account.
2. Link this GitHub repo through **Workspace → Create → Git folder**.
3. Run `notebooks/01_setup.sql`, then create folders `customers`, `products`, `orders` inside the volume and upload the CSVs (only `orders_batch1.csv` first).
4. Run `02_bronze.sql` → `03_silver.sql` → `04_gold.sql`.
5. Upload `orders_batch2.csv`, re-run 02, 03 and 04 (see `05_incremental_and_delta.sql`).
6. Build a dashboard from the gold tables.

## Key concepts demonstrated
| Layer | What happens | Technique |
|---|---|---|
| Bronze | Raw copy, no business logic | COPY INTO (idempotent), `_metadata.file_path`, audit columns |
| Silver | Clean and conform | `try_cast`, `trim`, `initcap`, regex email check, `QUALIFY ROW_NUMBER()` dedupe, quarantine table |
| Gold | Business metrics | Joins, aggregations, window `RANK()`, customer segmentation |

Other features: Delta time travel (`DESCRIBE HISTORY`, `VERSION AS OF`), table comments, lineage graph, `OPTIMIZE`.

## Results / screenshots
Add screenshots: catalog tree, volume files, bronze counts, quarantine report, gold charts, lineage, GitHub commit.

## Key learnings
- Bronze keeps raw truth, Silver enforces quality, Gold serves the business.
- Never silently drop bad data: quarantine it with a reason.
- COPY INTO makes ingestion safe to re-run.
- Unity Catalog gives governance and lineage for free.

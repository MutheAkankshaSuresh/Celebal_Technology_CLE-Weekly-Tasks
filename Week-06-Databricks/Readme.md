# 🏗️ Celebal Retail Lakehouse: Medallion Architecture on Databricks

> An end-to-end **Bronze → Silver → Gold** data pipeline built on **Databricks Free Edition** with **Unity Catalog, Volumes, serverless compute, Delta Lake, SQL and Git folders**.

![Databricks](https://img.shields.io/badge/Databricks-Free%20Edition-FF3621?logo=databricks&logoColor=white)
![Delta Lake](https://img.shields.io/badge/Delta-Lake-00ADD8)
![Unity Catalog](https://img.shields.io/badge/Unity-Catalog-1B3139)
![SQL](https://img.shields.io/badge/Language-SQL-blue)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)

**Author:** YOUR NAME  |  **Program:** Data Engineering Internship, Celebal Technologies  |  **Assessment date:** 16-Nov-2026

---

## 📌 1. Project Overview

Retail data usually arrives messy: duplicate orders, missing customers, invalid quantities, inconsistent casing and bad dates. This project ingests raw retail CSV files, cleans and validates them, and produces **business-ready analytics tables** using the **Medallion Architecture**.

**Business questions answered**
- Which cities and products generate the most revenue?
- How does revenue trend month by month?
- Who are our most valuable customers?
- How much incoming data is bad, and why?

## 🎯 2. Objectives

| # | Assessment requirement | How it is covered |
|---|---|---|
| 1 | Unity Catalog setup and platform walkthrough | Catalog, 3 schemas and a volume created; workspace, SQL editor, serverless compute explored |
| 2 | Create a catalog, schema and volume | `celebal_catalog` with `bronze`, `silver`, `gold` and volume `bronze.landing` |
| 3 | Upload files to the volume and query them in the SQL editor | CSVs uploaded to the volume and loaded and queried with SQL |
| 4 | Link GitHub using Git folders | This repository is connected through a Databricks Git folder; notebooks committed from Databricks |
| ➕ | Medallion transformation (bonus) | Full Bronze → Silver → Gold pipeline with data quality handling |

## 🧱 3. Architecture

```mermaid
flowchart LR
    A[Raw CSV files<br/>customers, products, orders] --> B[(Unity Catalog Volume<br/>bronze.landing)]
    B -->|COPY INTO| C[🥉 BRONZE<br/>raw tables + audit columns]
    C -->|clean, cast, dedupe, validate| D[🥈 SILVER<br/>customers, products, orders]
    C -->|invalid rows| Q[🚧 orders_quarantine<br/>with reject reason]
    D -->|join + aggregate| E[🥇 GOLD<br/>daily_sales, city_sales, top_products,<br/>monthly_sales_by_category, customer_360]
    E --> F[📊 Visualizations]
```

**Unity Catalog layout**

```
celebal_catalog                (catalog)
├── bronze                     (schema)  raw data as-is
│   ├── landing                (volume)  uploaded CSV files
│   ├── customers · products · orders
├── silver                     (schema)  cleaned and validated
│   ├── customers · products · orders · orders_quarantine
│   └── v_orders_validated     (view)
└── gold                       (schema)  business aggregates
    ├── daily_sales · monthly_sales_by_category · city_sales
    ├── top_products · customer_360
    └── v_order_status_by_category (view)
```

## 📂 4. Repository Structure

```
├── data/
│   ├── customers/customers.csv
│   ├── products/products.csv
│   └── orders/orders_batch1.csv, orders_batch2.csv
├── notebooks/
│   ├── 01_setup.sql                    # catalog, schemas, volume
│   ├── 02_bronze.sql                   # raw ingestion with COPY INTO
│   ├── 03_silver.sql                   # cleaning, dedupe, quarantine
│   ├── 04_gold.sql                     # business aggregates
│   └── 05_incremental_and_delta.sql    # incremental load, time travel, lineage
├── clean_data/                         # exported silver and gold outputs
│   ├── silver_orders_csv.csv
│   ├── gold_city_sales_csv.csv
│   └── gold_customer_360_csv.csv
├── screenshots/                        # evidence for each step
└── README.md
```

## 🗃️ 5. Dataset

Synthetic retail data with **deliberately injected quality issues** so the pipeline has real work to do.

| File | Raw rows | Issues injected |
|---|---|---|
| `customers.csv` | 155 | duplicates, extra spaces, mixed-case names and cities, invalid or missing emails |
| `products.csv` | 15 | clean reference data (category, price) |
| `orders_batch1.csv` | 2,060 | duplicates, missing or orphan customers, unknown products, zero or negative quantity, bad dates, mixed-case status and payment method |
| `orders_batch2.csv` | 515 | same issues, used to demonstrate **incremental loading** |

## ⚙️ 6. Pipeline Details

### 🥉 Bronze: raw ingestion
- Loads files **as-is** (all columns as strings) from the volume into Delta tables.
- Uses `COPY INTO`, which is **idempotent**: re-running it never loads the same file twice.
- Adds audit columns: `_source_file` (from `_metadata.file_path`) and `_ingested_at`.

### 🥈 Silver: cleaned and validated

| Problem | Fix |
|---|---|
| Wrong data types | `try_cast`, `try_to_date` (bad values become NULL instead of crashing) |
| `" pune "`, `"PUNE"` | `trim` + `initcap` → `Pune` |
| `"UPI"`, `" upi "`, `"COMPLETED"` | `trim` + `upper` / `lower` standardization |
| Invalid emails | regex validation; invalid values set to NULL |
| Duplicate records | `QUALIFY ROW_NUMBER() OVER (PARTITION BY ... ORDER BY _ingested_at DESC) = 1` |
| Orphan customers, unknown products, bad quantity or date | routed to **`silver.orders_quarantine`** with a `dq_reason` |
| Missing revenue | `revenue = quantity × unit_price × (1 − discount_pct/100)` |

> Rejected rows are **never silently dropped**. They are stored with a reason so they can be audited.

### 🥇 Gold: business-ready tables

| Table | Purpose |
|---|---|
| `daily_sales` | orders, units and revenue per day |
| `monthly_sales_by_category` | monthly revenue trend by product category |
| `city_sales` | revenue and orders per city |
| `top_products` | products ranked by revenue (window `RANK()`) |
| `customer_360` | one row per customer: orders, lifetime value, last order date, segment |

Only orders with status `completed` count towards revenue.

## 📊 7. Results (from the actual pipeline output)

### Data quality funnel

| Stage | Rows |
|---|---|
| Raw orders ingested into Bronze (both batches) | 2,575 |
| After removing duplicate order IDs | 2,500 |
| ✅ Valid rows in `silver.orders` | **2,347** |
| 🚧 Rejected into quarantine | **153** (about 6%) |

> Run `SELECT dq_reason, COUNT(*) FROM celebal_catalog.silver.orders_quarantine GROUP BY dq_reason;` for the breakdown by reason.

### Order status mix (Silver)

| Status | Orders | Share |
|---|---|---|
| Completed | 1,889 | 80.5% |
| Returned | 236 | 10.1% |
| Cancelled | 222 | 9.5% |

### Key business insights (Gold, completed orders only)

- 💰 **Total revenue: ₹39,923,635** (about ₹3.99 crore) from 1,889 completed orders.
- 🏙️ **Top city by revenue: Pune (₹5,548,360)**, followed by Ahmedabad (₹5,309,035) and Bengaluru (₹4,615,620). Ahmedabad has the **most orders (287)**, while Chennai is the weakest city (₹2,050,725).
- 💻 **Laptops are the top product**, generating about **₹14.2M, roughly 36% of all revenue**. Tablets and Phones follow at about ₹5.4M and ₹5.2M.
- 📅 **Best month: November (₹5.06M)**, followed by February (₹4.38M) and July (₹4.13M). The weakest month is May (₹2.07M).
- 💳 **UPI (₹11.2M) and Net Banking (₹11.1M)** are the most-used payment methods by revenue.
- 👑 **Top customer: Karan Singh (ID 111, Pune)** with a lifetime value of **₹826,875** across 22 orders.

### Customer segmentation (`customer_360`)

| Segment | Rule (lifetime value) | Customers |
|---|---|---|
| Platinum | ≥ ₹100,000 | 140 |
| Gold | ≥ ₹50,000 | 9 |
| Silver | ≥ ₹10,000 | 1 |
| Bronze | below ₹10,000 | 0 |

> 📝 **Observation:** the median customer spends about ₹241K, so the ₹100K Platinum threshold is too low for this dataset and 93% of customers land in one segment. A good next step is percentile-based thresholds (for example top 10% = Platinum).

### Incremental load proof

| Source file | Rows in Silver |
|---|---|
| `orders_batch1.csv` | 1,879 |
| `orders_batch2.csv` | 468 |

After uploading batch 2 and re-running the notebooks, only the new file was loaded; batch 1 was skipped by `COPY INTO`.

## 🚀 8. How to Run

1. **Sign up** for [Databricks Free Edition](https://www.databricks.com/learn/free-edition).
2. **Link this repo:** Workspace → Create → Git folder → paste the repo URL. (Needs a GitHub personal access token with `repo` scope under Settings → Linked accounts.)
3. **Run `01_setup.sql`.** If `CREATE CATALOG` is not allowed, use the default `workspace` catalog and replace `celebal_catalog` everywhere.
4. **Create folders** `customers`, `products`, `orders` inside `Catalog → celebal_catalog → bronze → landing`, and upload the CSVs from `/data` (only `orders_batch1.csv` at first).
5. **Run** `02_bronze.sql` → `03_silver.sql` → `04_gold.sql`.
6. **Incremental test:** upload `orders_batch2.csv`, then re-run 02 → 03 → 04.
7. **Run `05_incremental_and_delta.sql`** for time travel and the lineage graph.
8. **Commit and push** from the Git folder (branch name → Commit & Push).

## 🔑 9. Key Concepts Demonstrated

- **Unity Catalog hierarchy:** Metastore → Catalog → Schema → Tables, Views, Volumes
- **Volumes** for non-tabular files and **Delta tables** for structured data
- **Serverless compute:** no cluster setup required
- **Idempotent ingestion** with `COPY INTO`
- **Data quality patterns:** safe casting, standardization, deduplication, quarantine
- **Window functions:** `ROW_NUMBER`, `RANK`
- **Delta time travel:** `DESCRIBE HISTORY`, `VERSION AS OF`
- **Governance:** table comments and column-level lineage
- **Version control** with Databricks Git folders

## 📸 10. Screenshots

| Step | Screenshot |
|---|---|
| Workspace, Catalog, SQL Editor, Serverless compute | `screenshots/01_platform.png` |
| Catalog, schemas and volume created | `screenshots/02_unity_catalog.png` |
| Files uploaded to the volume | `screenshots/03_volume_files.png` |
| Bronze row counts | `screenshots/04_bronze.png` |
| Silver data quality report | `screenshots/05_silver_dq.png` |
| Gold charts | `screenshots/06_gold_charts.png` |
| Lineage graph | `screenshots/07_lineage.png` |
| Git folder commit and GitHub repo | `screenshots/08_git.png` |

## 💡 11. Key Learnings

1. **Bronze keeps the raw truth, Silver enforces quality, Gold serves the business.** Separating the layers makes issues easy to trace.
2. **Never silently drop bad data.** The quarantine table turned about 6% rejected rows into an auditable asset.
3. **Idempotent loads** (`COPY INTO`) make pipelines safe to re-run.
4. **Unity Catalog** gives governance, discoverability and lineage with almost no setup.
5. **Thresholds need calibration:** the customer segmentation showed why business rules should be checked against real data distributions.

## 🔮 12. Future Improvements

- Replace full-refresh Silver and Gold with **incremental `MERGE`** logic
- Use **Auto Loader** or **Lakeflow Declarative Pipelines** with expectations for continuous ingestion
- Schedule the pipeline with **Jobs** and add failure alerts
- Build a **Databricks dashboard** on the gold tables
- Switch customer segments to percentile-based thresholds
- Add unit tests for data quality rules

## 📬 Contact

**YOUR NAME**: [LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)

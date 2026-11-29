# Celebal Technologies — CLE Data Engineering Learning Journey

<p align="center">
  <strong>Hands-on Weekly Tasks & Projects | Weeks 1–5</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Program-Celebal%20Technologies%20CLE-blue?style=for-the-badge" alt="Celebal Technologies CLE" />
  <img src="https://img.shields.io/badge/Domain-Data%20Engineering-orange?style=for-the-badge" alt="Data Engineering" />
  <img src="https://img.shields.io/badge/Weeks%201%E2%80%935-Completed-success?style=for-the-badge" alt="Weeks 1 to 5 completed" />
</p>

<p align="center">
  <em>Learn · Build · Test · Analyse · Improve</em>
</p>

---

## About This Repository

This repository documents my hands-on learning and weekly practical assignments completed as part of the **Celebal Technologies CLE Data Engineering Learning Program**.

Across Weeks 1–5, I worked with real-world NYC Yellow Taxi trip data and progressively explored SQL analytics, data pipelines, distributed processing, version control, software design practices, and dimensional data warehousing. Each week builds on the previous one—from working with source data to designing analytics-ready data models.

> **Progress:** Weeks 1, 2, 3, 4, and 5 — **Completed** ✅

---

## Weekly Learning Roadmap

| Week | Focus Area | Tools / Technologies | Practical Work |
|---|---|---|---|
| **01** | SQL & Relational Data Analysis | MySQL 8, MySQL Workbench, Python, Pandas, PyArrow | Created a database, ingested and validated NYC Taxi data, wrote SQL queries, joins, aggregations, CTEs, and window functions. |
| **02** | Python for Data Engineering | Databricks, PySpark, Delta Lake, SQL, Unity Catalog | Built a Bronze–Silver–Gold pipeline, cleaned and enriched data, created Gold analytics tables, benchmarked table layouts, and prepared dashboard queries. |
| **03** | Git & GitHub Fundamentals | Git, GitHub, PowerShell, VS Code | Practiced commits, branches, pull requests, code review, merge conflict resolution, and repository hygiene. |
| **04** | Code Design Principles | Python, pytest, Ruff, VS Code | Refactored pipeline code into reusable modules, introduced configuration and logging, added type hints, and implemented unit tests and linting. |
| **05** | Data Modelling & Data Warehousing | MySQL 8, SQL, Star Schema, SCD | Designed and implemented a dimensional warehouse with a fact table, dimensions, SCD Type 1 and Type 2 demonstrations, validation checks, and analytical queries. |

---

## Projects & Key Implementations

### Week 01 — SQL: NYC Taxi Data Analysis

- Set up the `nyc_taxi` relational database and its tables.
- Loaded NYC Yellow Taxi trip data and taxi-zone lookup information.
- Performed data validation and basic profiling.
- Practiced filtering, joins, grouping, `HAVING`, and Common Table Expressions (CTEs).
- Used window functions such as `RANK()`, `ROW_NUMBER()`, running totals, and `LAG()`.

**Key takeaway:** Building a strong SQL foundation for querying, validating, and analysing structured data.

### Week 02 — NYC Taxi Pipeline on Databricks

- Developed a batch pipeline using PySpark on Databricks.
- Applied the **Medallion Architecture**:
  - **Bronze:** ingestion of source records with data types and audit columns.
  - **Silver:** cleaning, validation, deduplication, and derived columns.
  - **Gold:** analytics-ready summaries for daily trends, hourly demand, and pickup zones.
- Worked with Delta tables and Unity Catalog.
- Compared baseline, partitioned, liquid-clustered, and Z-ordered table layouts.
- Prepared dashboard queries and a sequential Databricks Workflow.

**Key takeaway:** Understanding the lifecycle of data from raw ingestion to curated analytical outputs.

### Week 03 — Git & GitHub Fundamentals

- Practiced repository setup and tracking changes.
- Used staging, commits, and meaningful commit history.
- Created and worked with feature branches.
- Practiced Pull Request workflows and code review.
- Explored merge conflict resolution and `.gitignore` for repository hygiene and secret protection.

**Key takeaway:** Using version control to manage changes and collaborate through a structured workflow.

### Week 04 — Code Design Principles

- Refactored pipeline logic into smaller, purpose-focused Python modules.
- Applied **Single Responsibility** and **DRY** principles.
- Centralised configuration and environment-based settings.
- Added logging, type hints, and clear error handling.
- Wrote unit tests with `pytest` and checked code quality with `ruff`.

**Key takeaway:** Designing Python code that is modular, reusable, maintainable, and testable.

### Week 05 — Data Modelling: Star Schema & Slowly Changing Dimensions

- Converted the Week 1 normalised source into a dimensional data warehouse design.
- Implemented one fact table and three dimensions:
  - `fact_trips`
  - `dim_date`
  - `dim_zone`
  - `dim_payment_type`
- Demonstrated **SCD Type 1** (overwrite) and **SCD Type 2** (historical versions).
- Used surrogate keys, unknown members, and date-effective joins.
- Loaded and reconciled fact data; ran integrity checks and business analysis queries.

**Key takeaway:** Understanding dimensional modelling, preserving attribute history, and validating warehouse loads.

---

## Technology Stack

<p>
  <img src="https://img.shields.io/badge/SQL-4479A1?style=flat-square&logo=mysql&logoColor=white" alt="SQL" />
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PySpark-E25A1C?style=flat-square&logo=apachespark&logoColor=white" alt="PySpark" />
  <img src="https://img.shields.io/badge/Databricks-FF3621?style=flat-square&logo=databricks&logoColor=white" alt="Databricks" />
  <img src="https://img.shields.io/badge/Delta%20Lake-00ADD8?style=flat-square" alt="Delta Lake" />
  <img src="https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white" alt="Git" />
  <img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white" alt="GitHub" />
  <img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest" />
  <img src="https://img.shields.io/badge/Ruff-D7FF64?style=flat-square&logo=ruff&logoColor=black" alt="Ruff" />
  <img src="https://img.shields.io/badge/VS%20Code-007ACC?style=flat-square&logo=visualstudiocode&logoColor=white" alt="VS Code" />
</p>

- **Database & SQL:** MySQL 8, SQL, MySQL Workbench
- **Data Processing:** Python, Pandas, PyArrow, PySpark
- **Data Platform:** Databricks, Unity Catalog, Delta Lake, Workflows
- **Engineering Practices:** Git, GitHub, branching, Pull Requests, code review
- **Code Quality:** Modular design, type hints, logging, pytest, Ruff
- **Data Warehousing:** Star Schema, fact/dimension tables, surrogate keys, SCD Type 1 & 2

---

## Data & Project Context

The weekly projects use the **NYC Yellow Taxi Trip Records** as a practical dataset for SQL analysis, pipeline engineering, transformations, and warehouse modelling.

Dataset source: [NYC Taxi & Limousine Commission — Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

Raw data files are not included in this repository where they are large; refer to the individual week’s README for dataset preparation and execution instructions.

---

## Skills Developed

- SQL querying, joins, aggregation, CTEs, and window functions
- Relational database setup, ingestion, and validation
- Batch data pipeline development with PySpark
- Medallion Architecture and Delta Lake concepts
- Data cleaning, transformation, and analytical aggregation
- Performance benchmarking and data layout optimisation concepts
- Git-based version control and collaborative workflows
- Modular Python design and maintainability
- Unit testing, linting, logging, and configuration management
- Dimensional modelling, Star Schema, and SCD Type 1 / Type 2
- Data reconciliation and warehouse integrity checks
- Turning data into business-oriented insights

---

## Repository Structure

```text
Celebal_Technology_CLE-Weekly-Tasks/
├── Week-01-SQL/
├── Week-02-Python-DataEngineer/
├── Week-03-Git-GitHub/
├── Week-04-Code-Design/
├── Week-05-Data_Modelling/
└── README.md

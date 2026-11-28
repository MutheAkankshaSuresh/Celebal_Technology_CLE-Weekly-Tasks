# 🚕 Week 01 – SQL | Data Engineering

<p align="center">
  <strong>Celebal Technologies – CLE Data Engineering Learning Program</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Week-01-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Domain-Data%20Engineering-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Database-MySQL%208-4479A1?style=for-the-badge&logo=mysql&logoColor=white" />
  <img src="https://img.shields.io/badge/Language-SQL-lightgrey?style=for-the-badge" />
</p>

---

## 📌 1. Project Overview

This project focuses on strengthening SQL fundamentals through hands-on analysis of real-world **NYC Yellow Taxi Trip Records (January–March 2024)**.

The objective is to build a relational database, load and validate taxi trip data, and perform analytical queries using SQL concepts such as filtering, joins, aggregations, Common Table Expressions (CTEs), and window functions.

## 🎯 2. Learning Objectives

- Understand SQL fundamentals and query execution.
- Retrieve and filter records using `SELECT` and `WHERE`.
- Combine relational tables using different types of joins.
- Perform aggregations using `GROUP BY` and `HAVING`.
- Write modular queries using CTEs.
- Apply window functions for analytical calculations.
- Analyse real-world transportation data.

## 🛠️ 3. Technologies Used

| Technology | Purpose |
|---|---|
| MySQL 8 | Relational database management |
| MySQL Workbench | SQL execution and database management |
| VS Code | Code editing and project development |
| Python | Dataset ingestion |
| Pandas | Data processing |
| PyArrow | Parquet file handling |

## 📊 4. Dataset Information

**Dataset:** NYC Yellow Taxi Trip Records – 2024

**Source:** [NYC Taxi & Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

**Monthly datasets:**
- January 2024
- February 2024
- March 2024

**Additional dataset:** Taxi Zone Lookup (`taxi_zone_lookup.csv`)

The project supports loading approximately **1.5 million records by default** (up to 500,000 records per month), with an option to load the complete datasets.

## 📁 5. Project Structure

```text
Week-01-SQL/
│
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   └── NYC Taxi dataset files
│
├── scripts/
│   └── load_data.py
│
├── sql/
│   ├── 00_schema.sql
│   ├── 01_data_checks.sql
│   ├── 02_basic_queries.sql
│   └── 03_window_queries.sql
│
└── screenshots/
    └── Query execution screenshots
```

## 💻 6. Implementation Tasks

### Task 1.1.1 – Database Setup & Data Loading

- Installed and configured MySQL 8.
- Created the `nyc_taxi` database and required tables.
- Prepared January, February, and March 2024 taxi datasets.
- Loaded taxi trip data and zone lookup information.
- Performed data validation checks.

### Task 1.1.2 – SQL Query Practice

Implemented **10 SQL queries** covering essential data analysis concepts.

| Queries | Concepts |
|---|---|
| Q1–Q2 | Filtering using `WHERE` |
| Q3–Q5 | Joins and `GROUP BY` |
| Q6–Q7 | Filtering aggregated results using `HAVING` |
| Q8–Q10 | Common Table Expressions (CTEs) |

### Task 1.1.3 – SQL Window Functions

Implemented analytical queries using SQL window functions.

| Query | Function / Concept | Purpose |
|---|---|---|
| Q11 | `RANK()` | Rank records based on revenue |
| Q12 | Running Total | Calculate cumulative revenue |
| Q13 | `ROW_NUMBER()` | Find the top 3 records per borough |
| Q14 | `LAG()` | Compare values with the previous row (Bonus) |

## ⚙️ 7. How to Run the Project

### Prerequisites

- MySQL Server 8
- MySQL Workbench
- Python
- VS Code

### Step 1 – Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2 – Configure Environment Variables

Copy `.env.example` to `.env` and configure your MySQL credentials.

### Step 3 – Create Database Tables

```bash
mysql -u root -p < sql/00_schema.sql
```

### Step 4 – Load NYC Taxi Data

```bash
python scripts/load_data.py --trips data/yellow_tripdata_2024-01.parquet data/yellow_tripdata_2024-02.parquet data/yellow_tripdata_2024-03.parquet --zones data/taxi_zone_lookup.csv
```

The default configuration loads up to 500,000 records per month.

To load all available records:

```bash
python scripts/load_data.py --trips data/yellow_tripdata_2024-01.parquet data/yellow_tripdata_2024-02.parquet data/yellow_tripdata_2024-03.parquet --zones data/taxi_zone_lookup.csv --limit 0
```

### Step 5 – Validate Data

Execute `sql/01_data_checks.sql` in MySQL Workbench to verify:

- Total trip records
- Taxi zone records
- Available date ranges

### Step 6 – Execute SQL Queries

Run the following SQL files in MySQL Workbench:

1. `sql/02_basic_queries.sql`
2. `sql/03_window_queries.sql`

Execute the queries individually and analyse the results.

## 📸 8. Screenshots

Add screenshots of your database setup, data validation, SQL query outputs, and window function results in the `screenshots/` folder.

## 📈 9. Key Learnings

- Relational database creation and management.
- Loading and validating real-world datasets.
- SQL filtering, joins, and aggregations.
- Writing reusable queries using CTEs.
- Analytical problem-solving with window functions.
- Understanding SQL-based data analysis workflows.

## 🏆 10. Learning Outcome

Gained practical experience in SQL and relational database management by working with real-world NYC Yellow Taxi data. Applied core SQL concepts and analytical techniques to extract meaningful insights from large datasets.

---

<p align="center">
  <strong>🎓 Celebal Technologies – CLE</strong><br/>
  Data Engineering Learning Program | Week 01
</p>

<p align="center">
  <em>Learn • Build • Analyse • Improve</em>
</p>

# Week 01 – SQL | Data Engineering

**Learning Program:** Celebal Technologies – CLE  
**Topic:** SQL  
**Tools:** MySQL 8, MySQL Workbench, VS Code, Python  
**Dataset:** NYC Yellow Taxi Trip Records (January–March 2024)

---

## 1. Overview

This week focuses on building SQL fundamentals through hands-on practice using the NYC Yellow Taxi dataset.

The project involves loading taxi trip data into MySQL, performing data validation, writing SQL queries, and applying window functions to analyse trip and revenue information.

## 2. Learning Objectives

- Understand SQL query execution and logical query order.
- Retrieve and filter data using SELECT and WHERE.
- Perform joins between relational tables.
- Aggregate data using GROUP BY and HAVING.
- Use Common Table Expressions (CTEs).
- Apply SQL window functions.
- Analyse real-world taxi trip data.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| MySQL 8 | Relational database |
| MySQL Workbench | SQL execution and database management |
| VS Code | Code editing |
| Python | Dataset loading |
| Pandas | Data processing |
| PyArrow | Parquet file handling |

## 4. Dataset Information

**NYC Yellow Taxi Trip Records – 2024**

Source: [NYC Taxi & Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

Monthly datasets:
- January 2024
- February 2024
- March 2024

Additional dataset:
- Taxi Zone Lookup – `taxi_zone_lookup.csv`

The project processes approximately 1.5 million trip records by default (500,000 records per month) and supports loading the full datasets.

## 5. Project Structure

```text
Week-01-SQL/
│
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   └── (NYC Taxi dataset files)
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
    └── (Query execution screenshots)
```

## 6. Implementation Tasks

### Task 1.1.1 – Database Setup and Data Loading

- Install and configure MySQL 8.
- Create the `nyc_taxi` database.
- Create the required database tables.
- Load January, February and March 2024 taxi trip data.
- Load the Taxi Zone Lookup dataset.
- Validate the imported records.

### Task 1.1.2 – SQL Query Practice

Implemented 10 basic SQL queries covering:

| Query | Concepts |
|---|---|
| Q1–Q2 | Filtering |
| Q3–Q5 | Joins and GROUP BY |
| Q6–Q7 | HAVING |
| Q8–Q10 | Common Table Expressions (CTEs) |

### Task 1.1.3 – Window Functions

Implemented the following window function queries:

| Query | Concept | Description |
|---|---|---|
| Q11 | RANK() | Ranking based on revenue |
| Q12 | Running Total | Cumulative revenue calculation |
| Q13 | ROW_NUMBER() | Top 3 records per borough |
| Q14 | LAG() | Previous-row comparison (Bonus) |

## 7. How to Run the Project

### Prerequisites

- MySQL Server 8
- Python
- VS Code
- Required Python packages

### Step 1: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure environment variables

Copy `.env.example` to `.env` and configure your MySQL credentials.

### Step 3: Create database tables

```bash
mysql -u root -p < sql/00_schema.sql
```

### Step 4: Load NYC Taxi data

```bash
python scripts/load_data.py --trips data/yellow_tripdata_2024-01.parquet data/yellow_tripdata_2024-02.parquet data/yellow_tripdata_2024-03.parquet --zones data/taxi_zone_lookup.csv
```

The default configuration loads up to 500,000 records per month.

To load all available records:

```bash
python scripts/load_data.py --trips data/yellow_tripdata_2024-01.parquet data/yellow_tripdata_2024-02.parquet data/yellow_tripdata_2024-03.parquet --zones data/taxi_zone_lookup.csv --limit 0
```

### Step 5: Validate the data

Execute:

```text
sql/01_data_checks.sql
```

Verify the trip record count, zone records and date ranges.

### Step 6: Execute SQL queries

Run the following SQL files in MySQL Workbench:

- `sql/02_basic_queries.sql`
- `sql/03_window_queries.sql`

Execute queries individually and inspect their results.

## 8. Expected Results

- MySQL database containing NYC Taxi trip records.
- Taxi Zone Lookup table.
- Data validation results.
- 10 basic SQL queries.
- 3 SQL window function queries.
- 1 bonus LAG() query.
- Screenshots documenting query execution.

## 9. Key Learnings

- Working with real-world structured datasets.
- Creating and managing relational database tables.
- Importing and validating large datasets.
- Writing SQL queries for data analysis.
- Understanding joins, aggregations and CTEs.
- Applying window functions to analytical problems.

## 10. Learning Outcome

Developed practical SQL and database management skills by working with real-world NYC Taxi trip data and implementing filtering, joins, aggregations, CTEs and window functions as part of the Celebal Technologies CLE Data Engineering Learning Program.

---

**Program:** Celebal Technologies – CLE  
**Week:** 01  
**Domain:** Data Engineering

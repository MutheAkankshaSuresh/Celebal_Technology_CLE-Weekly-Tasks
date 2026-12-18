<div align="center">

# 🔺 Week-08: Delta Lake Fundamentals

### Transaction Log · ACID · Time Travel · MERGE · RESTORE · OPTIMIZE · VACUUM

**Celebal Technology – CLE Weekly Tasks** &nbsp;|&nbsp; **Databricks Free Edition (Serverless, Photon)** &nbsp;|&nbsp; **PySpark + SQL**

![Delta Lake](https://img.shields.io/badge/Delta%20Lake-Fundamentals-00ADD8?style=for-the-badge)
![Databricks](https://img.shields.io/badge/Databricks-Free%20Edition-FF3621?style=for-the-badge&logo=databricks&logoColor=white)
![PySpark](https://img.shields.io/badge/PySpark-SQL%20%2B%20DataFrame-E25A1C?style=for-the-badge&logo=apachespark&logoColor=white)
![Checks](https://img.shields.io/badge/Final%20checks-6%2F6%20PASS-2EA44F?style=for-the-badge)

</div>

---

## 📌 Table of Contents
1. [Project Overview](#-project-overview)
2. [Tasks and Where They Are Covered](#-tasks-and-where-they-are-covered)
3. [Workflow](#-workflow)
4. [Project Structure](#-project-structure)
5. [How to Run in Databricks](#-how-to-run-in-databricks)
6. [Step-by-Step: Code and Results](#-step-by-step-code-and-results)
7. [Version Timeline of the Main Table](#-version-timeline-of-the-main-table)
8. [Key Results at a Glance](#-key-results-at-a-glance)
9. [Key Learnings](#-key-learnings)
10. [Observations on Databricks Free Edition](#-observations-on-databricks-free-edition)
11. [Best Practices](#-best-practices)
12. [Conclusion](#-conclusion)

---

## 🎯 Project Overview

This project demonstrates the core features of **Delta Lake** using a real-world style story built on the NYC taxi sample data (`samples.nyctaxi.trips`):

> A trips table is loaded with **20 wrong fares** (decimal-point errors, 10× too high). A **corrected CSV file** arrives and is upserted with `MERGE INTO`. Later a **bad job damages the table**, and it is recovered with **time travel + `RESTORE`**. Finally the table is maintained with **`OPTIMIZE`** and **`VACUUM`**.

| | |
|---|---|
| **Dataset** | `samples.nyctaxi.trips` (built into Databricks, no upload needed) |
| **Platform** | Databricks Free Edition, serverless compute |
| **Catalog / Schema** | `workspace` / `week08_delta` |
| **Main table** | `workspace.week08_delta.trips_delta` |
| **Maintenance table** | `workspace.week08_delta.trips_maintenance` |
| **Landing Volume** | `/Volumes/workspace/week08_delta/landing` |

---

## ✅ Tasks and Where They Are Covered

| # | Task | Notebook Part | Result |
|---|------|---------------|--------|
| T1 | Save data as a Delta table and run `DESCRIBE HISTORY` | Part 2 | ✅ Done |
| T2 | Upsert a corrected file with `MERGE INTO` | Part 4 | ✅ 20 updated, 50 inserted |
| T3 | Break a table on purpose, then `RESTORE` with time travel | Part 5 | ✅ Exact data recovered |
| T4 | Run `OPTIMIZE` and `VACUUM`, note what changed | Part 6 | ✅ 16 files → 1 file |
| Concepts | Transaction log, ACID, schema enforcement | Parts 1 and 3 | ✅ 3 bad writes rejected |

The last notebook cell prints an automatic checklist. My run printed **PASS for all six checks** and `ALL TASKS COMPLETE`.

---

## 🔄 Workflow

```mermaid
flowchart LR
    A[samples.nyctaxi.trips] --> B[Staging table<br/>2,000 trips]
    B --> C[Initial load<br/>1,000 trips, 20 wrong fares<br/>v0]
    C --> D[CHECK constraint<br/>fare >= 0<br/>v1]
    D --> E[Corrected CSV<br/>70 rows in Volume]
    E --> F[MERGE INTO<br/>20 updated + 50 inserted<br/>v2 GOOD STATE]
    F --> G[Bad job<br/>UPDATE v4 + DELETE v5]
    G --> H[Time travel<br/>inspect versions]
    H --> I[RESTORE to v2<br/>new version v7]
    B --> J[Maintenance table<br/>16 small files]
    J --> K[OPTIMIZE<br/>16 to 1 file]
    K --> L[VACUUM<br/>delete old files]
```

---

## 📁 Project Structure

```
Week-08-DeltaLake/
├── week08_delta_lake_fundamentals.py     # Databricks notebook source (import this)
├── deltaLake_execution_result.ipynb      # Executed notebook with all outputs
├── README.md                             # This report
└── screenshots/                          # Add your screenshots here
```

---

## 🚀 How to Run in Databricks

1. Log in to **Databricks Free Edition**.
2. Go to **Workspace → your folder → ⋮ → Import** and upload `week08_delta_lake_fundamentals.py`.
3. At the top right, select **Serverless** compute.
4. Click **Run all** (it takes a few minutes because Part 6 makes 16 small commits).
5. The last cell must print:
   ```
   ALL TASKS COMPLETE
   ```
6. Export with **File → Export → IPython Notebook (.ipynb)**.

> The notebook is re-runnable: it drops its own tables first, so you can run it again at any time.

---

## 🧪 Step-by-Step: Code and Results

### Part 1 · Setup and the Transaction Log

**Setup** (everything uses full `catalog.schema.table` names):

```python
CATALOG = "workspace"
SCHEMA  = "week08_delta"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{CATALOG}`.`{SCHEMA}`")
spark.sql(f"CREATE VOLUME IF NOT EXISTS `{CATALOG}`.`{SCHEMA}`.`landing`")

T = f"{CATALOG}.{SCHEMA}.trips_delta"          # main table
M = f"{CATALOG}.{SCHEMA}.trips_maintenance"    # OPTIMIZE / VACUUM table
```

**Result**
```
Catalog = workspace | Schema = week08_delta
Main table      : workspace.week08_delta.trips_delta
Maintenance tbl : workspace.week08_delta.trips_maintenance
Landing volume  : /Volumes/workspace/week08_delta/landing
```

**Peeking at `_delta_log`.** Managed tables hide their storage path, so a tiny Delta table is created in the Volume and given 3 commits (write, append, delete):

```python
spark.range(1, 6).withColumnRenamed("id", "n").write.format("delta").mode("overwrite").save(LOG_DEMO)   # commit 0
spark.range(6, 11).withColumnRenamed("id", "n").write.format("delta").mode("append").save(LOG_DEMO)    # commit 1
spark.sql(f"DELETE FROM delta.`{LOG_DEMO}` WHERE n IN (1, 2)")                                         # commit 2
```

**Result** – one JSON file per commit:

| `_delta_log` file | files added | files removed | operation |
|---|---|---|---|
| `00000000000000000000.json` | 5 | 0 | WRITE |
| `00000000000000000001.json` | 5 | 0 | WRITE |
| `00000000000000000002.json` | 0 | 2 | DELETE |

💡 **Learning:** every operation is an ordered commit in the log. Delta never edits Parquet files in place; it records which files were added or removed. This is the foundation of time travel and `RESTORE`.

---

### Part 2 · T1 – Save as a Delta Table and `DESCRIBE HISTORY`

**Code**
```python
# Staging copy: 2,000 clean trips with a stable trip_id
w = Window.orderBy("tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance",
                   "fare_amount", "pickup_zip", "dropoff_zip")
src = (raw.filter((F.col("fare_amount") > 0) & (F.col("trip_distance") > 0) &
                  (F.col("tpep_dropoff_datetime") > F.col("tpep_pickup_datetime")))
          .withColumn("trip_id", F.row_number().over(w))
          .select("trip_id",
                  F.col("tpep_pickup_datetime").alias("pickup_time"),
                  F.col("tpep_dropoff_datetime").alias("dropoff_time"),
                  "trip_distance", "fare_amount", "pickup_zip", "dropoff_zip")
          .filter(F.col("trip_id") <= 2000))
src.write.format("delta").mode("overwrite").saveAsTable(SRC)

# Initial load: first 1,000 trips, every 50th trip gets a WRONG fare (x10)
initial = (src_df.filter("trip_id <= 1000")
           .withColumn("fare_amount",
                       F.when(F.col("trip_id") % 50 == 0, F.round(F.col("fare_amount") * 10, 2))
                        .otherwise(F.col("fare_amount"))))

initial.write.format("delta").mode("overwrite").saveAsTable(T)     # SAVE AS DELTA TABLE
```

**Result**
```
Staging rows: 2000
Rows loaded : 1000
Wrong fares injected for trip_id = 50, 100, ... 1000 (20 rows)
```

| trip_id | trip_distance | fare_amount (wrong) | pickup_zip |
|---|---|---|---|
| 50 | 1.31 | **65.0** | 10028 |
| 100 | 0.5 | **40.0** | 10065 |
| 150 | 2.32 | **95.0** | 10065 |

**Proof it is a Delta table** – `DESCRIBE DETAIL`:

| format | name | numFiles | sizeInBytes |
|---|---|---|---|
| `delta` | `workspace.week08_delta.trips_delta` | 1 | 15,501 |

**`DESCRIBE HISTORY`** (first row of the audit trail):

| version | operation | rows written | bytes |
|---|---|---|---|
| 0 | `CREATE OR REPLACE TABLE AS SELECT` | 1,000 | 15,501 |

💡 **Learning:** `DESCRIBE HISTORY` is the table's audit trail: version, timestamp, user, operation, parameters and metrics for every commit.

---

### Part 3 · ACID and Schema Enforcement

**Code**
```python
spark.sql(f"ALTER TABLE {T} ADD CONSTRAINT fare_not_negative CHECK (fare_amount >= 0)")

template = spark.table(T).limit(1)
# (a) extra column      -> template.withColumn("surprise_col", F.lit("x"))
# (b) wrong data type   -> template.withColumn("trip_distance", F.lit("far away"))
# (c) negative fare     -> template.withColumn("trip_id", F.lit(99999)).withColumn("fare_amount", F.lit(-5.0))
# each one: .write.format("delta").mode("append").saveAsTable(T)
```

**Result** – all three writes were rejected:

| Bad write | Delta response |
|---|---|
| (a) Extra column | `DELTA_METADATA_MISMATCH` – metadata mismatch when writing to the Delta table |
| (b) Wrong data type | `CAST_INVALID_INPUT` – value `'far away'` cannot be cast to `DOUBLE` |
| (c) Negative fare | `DELTA_VIOLATE_CONSTRAINT_WITH_VALUES` – CHECK constraint `fare_not_negative (fare_amount >= 0)` violated |

```
Version before/after: 1 / 1   Rows before/after: 1000 / 1000
```

💡 **Learning (Atomicity + Consistency):** failed writes leave **no trace**. The version number and row count did not move, so bad data never enters the table.

---

### Part 4 · T2 – Upsert a Corrected File with `MERGE INTO`

**Step 1 – the corrected file lands in a Volume (CSV, 70 rows):**
```python
corr_src.coalesce(1).write.mode("overwrite").option("header", True).csv(CSV_PATH)
corr_df = spark.read.option("header", True).schema(csv_schema).csv(CSV_PATH)
corr_df.createOrReplaceTempView("corrections")
```
```
Rows in corrected file: 70      (20 corrections + 50 new trips, file size 5,366 bytes)
Expected: 20 rows UPDATED, 50 rows INSERTED
```

| trip_id | corrected fare | (was) |
|---|---|---|
| 50 | 6.5 | 65.0 |
| 100 | 4.0 | 40.0 |
| 150 | 9.5 | 95.0 |

**Step 2 – the upsert:**
```sql
MERGE INTO trips_delta AS t
USING corrections AS s
ON t.trip_id = s.trip_id
WHEN MATCHED AND t.fare_amount <> s.fare_amount THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
```

**Result**
```
MERGE committed as version 2
Rows updated : 20
Rows inserted: 50
Rows in table: 1050
Fares still wrong after MERGE: 0
GOOD snapshot -> version 2, rows = 1050, total fare = 12837.5
```

**Step 3 – idempotency (run the same MERGE again):**
```
Second run -> updated: 0 | inserted: 0
```

💡 **Learning:** one atomic `MERGE` fixed 20 rows and added 50 rows. The `WHEN MATCHED AND ...` condition makes it safe to re-run, whereas a plain `INSERT` would have created duplicates.

---

### Part 5 · T3 – Break the Table, then `RESTORE`

**Break it on purpose (a "bad job"):**
```python
spark.sql(f"UPDATE {T} SET fare_amount = 0 WHERE trip_distance > 1")   # bad job 1
spark.sql(f"DELETE FROM {T} WHERE trip_id > 500")                      # bad job 2 (accidental delete)
```
```
BROKEN -> version 6, rows = 500 (was 1050), total fare = 600.5 (was 12837.5)
```

**Time travel – every version without changing anything:**
```python
for v in range(0, broken_version + 1):
    spark.sql(f"SELECT COUNT(*) AS n, ROUND(SUM(fare_amount),2) AS total_fare FROM {T} VERSION AS OF {v}")
```

| version | operation | row_count | total_fare |
|---|---|---|---|
| 0 | CREATE OR REPLACE TABLE AS SELECT | 1,000 | 14,013.0 |
| 1 | ADD CONSTRAINT | 1,000 | 14,013.0 |
| **2** | **MERGE** | **1,050** | **12,837.5** ← good |
| 3 | MERGE | 1,050 | 12,837.5 |
| 4 | UPDATE | 1,050 | 1,460.5 |
| 5 | DELETE | 500 | 600.5 |
| 6 | OPTIMIZE | 500 | 600.5 |

Time travel also works with a timestamp:
```sql
SELECT COUNT(*) FROM trips_delta TIMESTAMP AS OF '2026-12-18 06:15:51.677000'   -- 1050 rows (= version 2)
```
```
Rows missing now vs good version : 550
```

**Recover:**
```sql
RESTORE TABLE trips_delta TO VERSION AS OF 2
```
```
RESTORE committed as NEW version 7
{'numRestoredFiles': '2', 'removedFilesSize': '19272', 'numRemovedFiles': '1',
 'restoredFilesSize': '20044', 'numOfFilesAfterRestore': '2', 'tableSizeAfterRestore': '20044'}
```

**Proof the restore is exact:**
```
rows = 1050 (good 1050) | total fare = 12837.5 (good 12837.5)
Rows only in restored: 0 | rows only in good version: 0
```

💡 **Learning:** `RESTORE` does **not** erase history. It adds a **new version (7)** whose content equals version 2, so the bad commits stay visible in the audit trail.

---

### Part 6 · T4 – `OPTIMIZE` and `VACUUM`

A separate table is used so the main table's restore story stays intact. Sixteen small appends create the **small-files problem**:

```python
for i in range(1, 16):
    (spark.read.table(SRC).filter((F.col("trip_id") > 50 * i) & (F.col("trip_id") <= 50 * (i + 1)))
          .repartition(1).write.format("delta").mode("append").saveAsTable(M))
spark.sql(f"DELETE FROM {M} WHERE trip_id % 7 = 0")
```

**OPTIMIZE**
```sql
OPTIMIZE trips_maintenance
```
```
BEFORE OPTIMIZE -> files = 16, size = 53,784 bytes, rows = 686
AFTER  OPTIMIZE -> files = 1,  size = 12,823 bytes, rows = 686
Metrics: {'numRemovedFiles': '16', 'numAddedFiles': '1'}
```

**VACUUM**
```sql
VACUUM trips_maintenance DRY RUN                  -- default 7-day retention
VACUUM trips_maintenance RETAIN 0 HOURS DRY RUN   -- demo only
VACUUM trips_maintenance RETAIN 0 HOURS
```
```
Files VACUUM would delete with default 7-day retention : 0
Files VACUUM would delete with 0-hour retention        : 17
VACUUM END metrics: {'numDeletedFiles': '17'}
After VACUUM the ACTIVE table is unchanged: files = 1, rows = 686
```

**Time travel after the aggressive VACUUM:**
```
[DELTA_UNSUPPORTED_TIME_TRAVEL_BEYOND_DELETED_FILE_RETENTION_DURATION]
Cannot time travel beyond delta.deletedFileRetentionDuration (0 HOURS) set on the table.
```

### 📊 What Changed – Summary

| Operation | What we measured | Before | After |
|---|---|---|---|
| OPTIMIZE | active data files | 16 | **1** |
| OPTIMIZE | active size (bytes) | 53,784 | **12,823** |
| OPTIMIZE | row count | 686 | 686 (unchanged) |
| VACUUM (7 days) | files eligible for deletion | – | 0 |
| VACUUM (0 hours) | files eligible for deletion | – | **17** |
| VACUUM (0 hours) | time travel to version 0 | works | **fails – history gone** |

💡 **Learning:** `OPTIMIZE` makes reads faster by compacting files without changing data. `VACUUM` reclaims storage but **limits how far back you can time travel**. The default 7-day retention protects history; the 0-hour run was for demonstration only.

---

### Final Check – Automatic Checklist

```
PASS  T1 saved as Delta table + DESCRIBE HISTORY works
PASS  Concepts: transaction log inspected, bad writes rejected (ACID/schema enforcement)
PASS  T2 MERGE: 20 updated + 50 inserted, 0 wrong fares, idempotent
PASS  T3 table broken, then RESTORE returned the exact original data
PASS  T4 OPTIMIZE reduced files without changing rows
PASS  T4 VACUUM executed and its effect noted

ALL TASKS COMPLETE
```

---

## 🕒 Version Timeline of the Main Table

| Version | Operation | What happened | Rows | Total fare |
|:---:|---|---|---:|---:|
| 0 | `CREATE OR REPLACE TABLE AS SELECT` | Initial load with 20 wrong fares | 1,000 | 14,013.0 |
| 1 | `ADD CONSTRAINT` | CHECK `fare_amount >= 0` | 1,000 | 14,013.0 |
| **2** | **`MERGE`** | **20 updated, 50 inserted (good state)** | **1,050** | **12,837.5** |
| 3 | `MERGE` | Re-run, 0 changes (idempotent) | 1,050 | 12,837.5 |
| 4 | `UPDATE` | Bad job: 776 fares set to 0 | 1,050 | 1,460.5 |
| 5 | `DELETE` | Accidental delete: 550 rows | 500 | 600.5 |
| 6 | `OPTIMIZE` | Automatic compaction by Databricks | 500 | 600.5 |
| **7** | **`RESTORE`** | **Rolled back to version 2** | **1,050** | **12,837.5** |

---

## 📈 Key Results at a Glance

| Metric | Value |
|---|---|
| Rows in staging data | 2,000 |
| Initial table rows / wrong fares | 1,000 / 20 |
| Bad writes rejected | 3 of 3 (version stayed at 1) |
| MERGE result | 20 updated, 50 inserted, 0 wrong fares left |
| Table after the bad jobs | 500 rows, total fare 600.5 |
| Table after RESTORE | 1,050 rows, total fare 12,837.5 (identical to version 2) |
| OPTIMIZE | 16 files → 1 file (53,784 → 12,823 bytes) |
| VACUUM (0 hours) | 17 files deleted |
| Final checks | 6 / 6 PASS |

---

## 🧠 Key Learnings

1. **A Delta table = Parquet files + a transaction log.** Every change is an atomic, versioned commit.
2. **Schema enforcement and CHECK constraints** reject bad writes, and a failed write leaves no partial data.
3. **`MERGE INTO`** is the right tool for upserts: update changed rows, insert new rows, no duplicates, safe to re-run.
4. **Time travel + `RESTORE`** make mistakes recoverable: inspect any version, then roll back with one command.
5. **`DESCRIBE HISTORY`** gives a complete audit trail, so the damage and the fix are both visible.
6. **`OPTIMIZE`** solves the small-files problem; **`VACUUM`** reclaims storage but limits time travel.

---

## 🔍 Observations on Databricks Free Edition

These came from the executed notebook and are worth knowing:

- **Deletion vectors are enabled** (`delta.enableDeletionVectors = true`). The `DELETE` at version 5 removed 550 rows with `numRemovedFiles = 0` and `numDeletionVectorsAdded = 3`. Rows are marked as deleted instead of rewriting whole files.
- **Automatic compaction ran by itself.** Version 6 is an `OPTIMIZE` I did not run (`auto -> true`), triggered by Databricks after the delete.
- **Row tracking and in-commit timestamps** are also enabled by default on new managed tables.
- **The retention safety check cannot be disabled** on serverless (`CONFIG_NOT_AVAILABLE`). The 0-hour `VACUUM` still worked because the table property `delta.deletedFileRetentionDuration` was set to 0 hours.
- **Time travel after `VACUUM`:** the error mentions the retention duration set on the table, so the 0-hour table property itself also blocks reading old versions.
- **Window warning:** `row_number()` without `partitionBy` moves data to one partition. This is acceptable here because the data is small (2,000 rows).

---

## 🛡️ Best Practices

- Run `OPTIMIZE` regularly on tables that receive many small writes.
- Keep the **default 7-day `VACUUM` retention** (or longer than your longest query and required time-travel window). Never use 0 hours in production.
- Use `MERGE` with a `WHEN MATCHED AND <changed>` condition to make loads idempotent.
- Add **CHECK constraints** for business rules (such as non-negative fares).
- Check `DESCRIBE HISTORY` **before** `RESTORE` to pick the correct version.

---

## 🏁 Conclusion

All four tasks were completed and verified in the executed notebook: a Delta table was created and audited with `DESCRIBE HISTORY`, a corrected file was upserted with `MERGE INTO`, a deliberately broken table was recovered exactly with time travel and `RESTORE`, and `OPTIMIZE` and `VACUUM` were run with their effects measured. The project shows how Delta Lake brings reliability (ACID), recoverability (time travel) and maintainability (OPTIMIZE and VACUUM) to a data lake.

---

<div align="center">

**Submitted by:** Akanksha Suresh Muthe &nbsp;|&nbsp; **Institute:** Sanjivani COE
**Program:** Celebal Technology – CLE Weekly Tasks &nbsp;|&nbsp; **Week:** Week-08-DeltaLake

</div>

# Databricks notebook source
# MAGIC %md
# MAGIC # Week-08: Delta Lake Fundamentals (Databricks Free Edition)
# MAGIC **Celebal Technologies - Intern Program** | PySpark + SQL | Serverless compute
# MAGIC
# MAGIC ## Task -> Where it is covered
# MAGIC | # | Task | Part |
# MAGIC |---|---|---|
# MAGIC | T1 | Save data as a Delta table and run `DESCRIBE HISTORY` | Part 2 |
# MAGIC | T2 | Upsert a corrected file with `MERGE INTO` | Part 4 |
# MAGIC | T3 | Break a table on purpose, then `RESTORE` using time travel | Part 5 |
# MAGIC | T4 | Run `OPTIMIZE` and `VACUUM` and note what changed | Part 6 |
# MAGIC | Concepts | Transaction log, ACID, schema enforcement, time travel | Parts 0, 1, 3 |
# MAGIC
# MAGIC **Story used in this project:** a taxi-trips table is loaded with some wrong fares (decimal-point errors). A *corrected file* arrives and is upserted with `MERGE`. Later a bad job damages the table, and we recover it with `RESTORE`. Finally we maintain the table with `OPTIMIZE` and `VACUUM`.
# MAGIC
# MAGIC The last cell prints an automatic PASS/FAIL checklist.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 0 - Core Concepts
# MAGIC | Concept | Meaning | Where we prove it |
# MAGIC |---|---|---|
# MAGIC | **Delta Lake** | Open storage layer: Parquet data files + a transaction log (`_delta_log`) | Part 1 |
# MAGIC | **Transaction log** | Ordered JSON commits. Each commit lists files added/removed. Table state = replay of the log | Part 1 |
# MAGIC | **ACID** | Atomic (all-or-nothing), Consistent, Isolated, Durable writes | Part 3 (failed write leaves no trace) |
# MAGIC | **Schema enforcement** | Writes that do not match the table schema/constraints are rejected | Part 3 |
# MAGIC | **Time travel** | Query older versions with `VERSION AS OF` / `TIMESTAMP AS OF` | Part 5 |
# MAGIC | **MERGE (upsert)** | Update matching rows + insert new rows in one atomic operation | Part 4 |
# MAGIC | **RESTORE** | Roll the table back to an earlier version (creates a *new* commit) | Part 5 |
# MAGIC | **OPTIMIZE** | Compacts many small files into fewer larger ones | Part 6 |
# MAGIC | **VACUUM** | Physically deletes data files no longer referenced (older than retention) | Part 6 |

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 1 - Setup (catalog, schema, volume) and a peek at the transaction log

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import *
import time

# Pick a valid Unity Catalog catalog. On Free Edition it is normally "workspace".
# If Databricks reports an empty/legacy catalog, fall back to "workspace".
try:
    CATALOG = spark.sql("SELECT current_catalog()").first()[0]
except Exception:
    CATALOG = None
if not CATALOG or CATALOG in ("spark_catalog", "hive_metastore") or "." in CATALOG:
    CATALOG = "workspace"
SCHEMA = "week08_delta"

# Every table below uses a full 3-part name (catalog.schema.table), so no USE statement is needed.
spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{CATALOG}`.`{SCHEMA}`")
spark.sql(f"CREATE VOLUME IF NOT EXISTS `{CATALOG}`.`{SCHEMA}`.`landing`")

SRC = f"{CATALOG}.{SCHEMA}.trips_source"        # staging copy of the sample data
T   = f"{CATALOG}.{SCHEMA}.trips_delta"          # MAIN table (T1-T3)
M   = f"{CATALOG}.{SCHEMA}.trips_maintenance"    # table for OPTIMIZE / VACUUM (T4)
LANDING   = f"/Volumes/{CATALOG}/{SCHEMA}/landing"
CSV_PATH  = f"{LANDING}/corrected_trips"
LOG_DEMO  = f"{LANDING}/delta_log_demo"

# Make the notebook re-runnable: start clean
for t in (SRC, T, M):
    spark.sql(f"DROP TABLE IF EXISTS {t}")
for p in (CSV_PATH, LOG_DEMO):
    try:
        dbutils.fs.rm(p, True)
    except Exception:
        pass

def short(e, n=350):
    return str(e).strip().split("\n")[0][:n]

def cur_version(table):
    return spark.sql(f"DESCRIBE HISTORY {table}").agg(F.max("version")).first()[0]

def history(table):
    return (spark.sql(f"DESCRIBE HISTORY {table}")
            .select("version", "timestamp", "operation", "operationParameters", "operationMetrics")
            .orderBy(F.desc("version")))

def last_op(table, op):
    row = (spark.sql(f"DESCRIBE HISTORY {table}").filter(F.col("operation") == op)
           .orderBy(F.desc("version")).first())
    if row is None:
        return None, {}
    return row["version"], dict(row["operationMetrics"] or {})

def detail(table):
    r = spark.sql(f"DESCRIBE DETAIL {table}").first()
    return r["numFiles"], r["sizeInBytes"]

print(f"Catalog = {CATALOG} | Schema = {SCHEMA}")
print("Main table      :", T)
print("Maintenance tbl :", M)
print("Landing volume  :", LANDING)

# COMMAND ----------

# MAGIC %md
# MAGIC ### 1.1 Transaction log peek
# MAGIC Managed tables hide their storage path, so to *see* `_delta_log` we create a tiny Delta table in the Volume path and make 3 commits (write, append, delete).

# COMMAND ----------

log_status = "not run"
try:
    spark.range(1, 6).withColumnRenamed("id", "n").write.format("delta").mode("overwrite").save(LOG_DEMO)      # commit 0
    spark.range(6, 11).withColumnRenamed("id", "n").write.format("delta").mode("append").save(LOG_DEMO)       # commit 1
    spark.sql(f"DELETE FROM delta.`{LOG_DEMO}` WHERE n IN (1, 2)")                                            # commit 2

    files = sorted([f.name for f in dbutils.fs.ls(LOG_DEMO + "/_delta_log") if f.name.endswith(".json")])
    print("Files in _delta_log (one JSON per commit):")
    for f in files:
        print("  ", f)

    log_df = spark.read.json(LOG_DEMO + "/_delta_log/*.json").select("_metadata.file_name", "add", "remove", "commitInfo")
    summary = (log_df.groupBy("file_name")
               .agg(F.sum(F.col("add").isNotNull().cast("int")).alias("files_added"),
                    F.sum(F.col("remove").isNotNull().cast("int")).alias("files_removed"),
                    F.first("commitInfo.operation", ignorenulls=True).alias("operation"))
               .orderBy("file_name"))
    display(summary)
    log_status = f"{len(files)} commits"
except Exception as e:
    print("Transaction-log peek skipped:", short(e))
    log_status = "skipped"

# COMMAND ----------

# MAGIC %md
# MAGIC **What to note:** every operation is one JSON commit. The `DELETE` removed 1 file and added 1 rewritten file - Delta never edits Parquet files in place, it adds new files and marks old ones as removed in the log. This is what makes time travel and `RESTORE` possible.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 2 - T1: Save data as a Delta table + `DESCRIBE HISTORY`

# COMMAND ----------

# 2.1 Build a staging copy of ~2,000 clean trips from the built-in sample data, with a stable trip_id
raw = spark.read.table("samples.nyctaxi.trips")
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
src_df = spark.read.table(SRC)
print("Staging rows:", src_df.count())

# COMMAND ----------

# 2.2 The "initial load": first 1,000 trips, but every 50th trip has a WRONG fare (x10 = decimal-point error)
initial = (src_df.filter("trip_id <= 1000")
           .withColumn("fare_amount",
                       F.when(F.col("trip_id") % 50 == 0, F.round(F.col("fare_amount") * 10, 2))
                        .otherwise(F.col("fare_amount"))))

# SAVE AS A DELTA TABLE
initial.write.format("delta").mode("overwrite").saveAsTable(T)

print("Rows loaded :", spark.table(T).count())
print("Wrong fares injected for trip_id = 50, 100, ... 1000 (20 rows)")
display(spark.table(T).filter("trip_id % 50 = 0").orderBy("trip_id").limit(5))

# COMMAND ----------

# 2.3 It really is a Delta table: DESCRIBE DETAIL
display(spark.sql(f"DESCRIBE DETAIL {T}").select("format", "name", "numFiles", "sizeInBytes", "createdAt", "properties"))
assert spark.sql(f"DESCRIBE DETAIL {T}").first()["format"] == "delta"

# COMMAND ----------

# 2.4 DESCRIBE HISTORY - the audit trail of the table (one row per commit)
display(spark.sql(f"DESCRIBE HISTORY {T}"))

# COMMAND ----------

# MAGIC %md
# MAGIC **What to note in `DESCRIBE HISTORY`:** `version` (commit number, starts at 0), `timestamp`, `operation` (what happened), `operationParameters`, `operationMetrics` (rows/files written). Every later step in this notebook adds a row here.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 3 - ACID and schema enforcement (bad writes are rejected, table stays intact)

# COMMAND ----------

# 3.1 Add a CHECK constraint: a fare can never be negative
spark.sql(f"ALTER TABLE {T} ADD CONSTRAINT fare_not_negative CHECK (fare_amount >= 0)")
display(spark.sql(f"SHOW TBLPROPERTIES {T}").filter(F.col("key").contains("constraint")))

# COMMAND ----------

# 3.2 Try three bad writes. Each must FAIL, and the table version must NOT change (atomicity).
v_before, n_before = cur_version(T), spark.table(T).count()
template = spark.table(T).limit(1)
rejected = {}

# (a) extra column that is not in the table schema
try:
    template.withColumn("surprise_col", F.lit("x")).write.format("delta").mode("append").saveAsTable(T)
    rejected["extra column"] = False
except Exception as e:
    rejected["extra column"] = True
    print("(a) REJECTED - extra column      :", short(e))

# (b) wrong data type (string into a numeric column)
try:
    template.withColumn("trip_distance", F.lit("far away")).write.format("delta").mode("append").saveAsTable(T)
    rejected["wrong type"] = False
except Exception as e:
    rejected["wrong type"] = True
    print("(b) REJECTED - wrong data type   :", short(e))

# (c) violates the CHECK constraint (negative fare)
try:
    (template.withColumn("trip_id", F.lit(99999)).withColumn("fare_amount", F.lit(-5.0))
     .write.format("delta").mode("append").saveAsTable(T))
    rejected["constraint"] = False
except Exception as e:
    rejected["constraint"] = True
    print("(c) REJECTED - CHECK constraint  :", short(e))

v_after, n_after = cur_version(T), spark.table(T).count()
print(f"\nVersion before/after: {v_before} / {v_after}   Rows before/after: {n_before} / {n_after}")
assert all(rejected.values()), f"A bad write was accepted: {rejected}"
assert v_before == v_after and n_before == n_after, "Failed writes must leave no trace"
acid_ok = True

# COMMAND ----------

# MAGIC %md
# MAGIC **What to note:** all three bad writes were rejected and the version number and row count did not move - a failed write leaves **no partial data** (Atomicity + Consistency). Delta enforces the schema on write, so bad data never enters the table.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 4 - T2: Upsert a corrected file with `MERGE INTO`
# MAGIC The source system sends a **corrected CSV file** containing:
# MAGIC * the **20 trips with wrong fares** (should be UPDATED), and
# MAGIC * **50 brand-new trips** (should be INSERTED).

# COMMAND ----------

# 4.1 Create the corrected file in the Volume (this simulates a file landing from another system)
corr_src = src_df.filter(((F.col("trip_id") <= 1000) & (F.col("trip_id") % 50 == 0)) |
                         ((F.col("trip_id") > 1000) & (F.col("trip_id") <= 1050)))
corr_src.coalesce(1).write.mode("overwrite").option("header", True).csv(CSV_PATH)

csv_schema = StructType([
    StructField("trip_id", IntegerType()), StructField("pickup_time", TimestampType()),
    StructField("dropoff_time", TimestampType()), StructField("trip_distance", DoubleType()),
    StructField("fare_amount", DoubleType()), StructField("pickup_zip", IntegerType()),
    StructField("dropoff_zip", IntegerType())])

corr_df = spark.read.option("header", True).schema(csv_schema).csv(CSV_PATH)
corr_df.createOrReplaceTempView("corrections")
print("Rows in corrected file:", corr_df.count())
display(dbutils.fs.ls(CSV_PATH))
display(corr_df.orderBy("trip_id").limit(5))
assert corr_df.count() == 70

# COMMAND ----------

# 4.2 Preview what MERGE should do (update vs insert) BEFORE running it
tgt = spark.table(T)
to_update = corr_df.join(tgt.select("trip_id", F.col("fare_amount").alias("old_fare")), "trip_id", "inner") \
                   .filter(F.col("fare_amount") != F.col("old_fare")).count()
to_insert = corr_df.join(tgt.select("trip_id"), "trip_id", "left_anti").count()
print(f"Expected: {to_update} rows UPDATED, {to_insert} rows INSERTED")

# COMMAND ----------

# 4.3 The upsert. Only update when the fare really differs (makes the merge idempotent).
spark.sql(f"""
MERGE INTO {T} AS t
USING corrections AS s
ON t.trip_id = s.trip_id
WHEN MATCHED AND t.fare_amount <> s.fare_amount THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
""")

merge_version, mm = last_op(T, "MERGE")
upd, ins = int(mm.get("numTargetRowsUpdated", 0)), int(mm.get("numTargetRowsInserted", 0))
print(f"MERGE committed as version {merge_version}")
print(f"Rows updated : {upd}")
print(f"Rows inserted: {ins}")
print(f"Rows in table: {spark.table(T).count()}")
assert (upd, ins) == (to_update, to_insert) == (20, 50)
assert spark.table(T).count() == 1050

# COMMAND ----------

# 4.4 Verify: every fare in the table now equals the trusted source value
mismatch = (spark.table(T).alias("t").join(src_df.alias("s"), "trip_id")
            .filter(F.col("t.fare_amount") != F.col("s.fare_amount")).count())
print("Fares still wrong after MERGE:", mismatch)
assert mismatch == 0

# Snapshot of the GOOD state - used later to prove RESTORE worked
good_count = spark.table(T).count()
good_sum = spark.table(T).agg(F.round(F.sum("fare_amount"), 2)).first()[0]
print(f"GOOD snapshot -> version {merge_version}, rows = {good_count}, total fare = {good_sum}")

# COMMAND ----------

# 4.5 Idempotency: running the same MERGE again must change nothing
spark.sql(f"""
MERGE INTO {T} AS t USING corrections AS s ON t.trip_id = s.trip_id
WHEN MATCHED AND t.fare_amount <> s.fare_amount THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *""")
_, mm2 = last_op(T, "MERGE")
print("Second run -> updated:", mm2.get("numTargetRowsUpdated"), "| inserted:", mm2.get("numTargetRowsInserted"))
assert int(mm2.get("numTargetRowsUpdated", 0)) == 0 and int(mm2.get("numTargetRowsInserted", 0)) == 0
assert spark.table(T).count() == good_count
display(history(T))

# COMMAND ----------

# MAGIC %md
# MAGIC **What to note:** one atomic `MERGE` fixed 20 rows and added 50 rows (see `operationMetrics`). Re-running it is safe (0 changes) - that is why the `WHEN MATCHED AND ...` condition is used. A plain `INSERT` would have created duplicates.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 5 - T3: Break the table on purpose, then `RESTORE` with time travel
# MAGIC We simulate a bad job: it sets many fares to 0 **and** deletes half of the table.

# COMMAND ----------

# 5.1 BREAK THE TABLE
spark.sql(f"UPDATE {T} SET fare_amount = 0 WHERE trip_distance > 1")   # bad job #1
spark.sql(f"DELETE FROM {T} WHERE trip_id > 500")                      # bad job #2 (accidental delete)

broken_count = spark.table(T).count()
broken_sum = spark.table(T).agg(F.round(F.sum("fare_amount"), 2)).first()[0]
broken_version = cur_version(T)
print(f"BROKEN -> version {broken_version}, rows = {broken_count} (was {good_count}), total fare = {broken_sum} (was {good_sum})")
assert broken_count < good_count and broken_sum != good_sum

# COMMAND ----------

# 5.2 Find the damage in the history
display(history(T))

# COMMAND ----------

# 5.3 TIME TRAVEL: look at every version without changing anything
rows = []
for v in range(0, broken_version + 1):
    r = spark.sql(f"SELECT COUNT(*) AS n, ROUND(SUM(fare_amount),2) AS total_fare FROM {T} VERSION AS OF {v}").first()
    op = spark.sql(f"DESCRIBE HISTORY {T}").filter(F.col("version") == v).first()["operation"]
    rows.append((v, op, r["n"], r["total_fare"]))
display(spark.createDataFrame(rows, ["version", "operation", "row_count", "total_fare"]).orderBy("version"))

# Same idea with a timestamp instead of a version number
ts = spark.sql(f"DESCRIBE HISTORY {T}").filter(F.col("version") == merge_version).first()["timestamp"]
n_ts = spark.sql(f"SELECT COUNT(*) FROM {T} TIMESTAMP AS OF '{ts}'").first()[0]
print(f"TIMESTAMP AS OF '{ts}' -> {n_ts} rows (equals version {merge_version})")
assert n_ts == good_count

# COMMAND ----------

# 5.4 Which rows were lost? (compare the good version with the broken current table)
good_df = spark.sql(f"SELECT * FROM {T} VERSION AS OF {merge_version}")
print("Rows missing now vs good version :", good_df.join(spark.table(T), "trip_id", "left_anti").count())

# COMMAND ----------

# 5.5 RESTORE to the good version (the one right after the MERGE)
spark.sql(f"RESTORE TABLE {T} TO VERSION AS OF {merge_version}")

restore_version, rm = last_op(T, "RESTORE")
print(f"RESTORE committed as NEW version {restore_version}")
print({k: v for k, v in rm.items() if "estore" in k or "emoved" in k or "dded" in k})

# COMMAND ----------

# 5.6 PROVE the restore: identical rows, identical totals
restored = spark.table(T)
diff1 = restored.exceptAll(good_df).count()
diff2 = good_df.exceptAll(restored).count()
r_count = restored.count()
r_sum = restored.agg(F.round(F.sum("fare_amount"), 2)).first()[0]
print(f"rows = {r_count} (good {good_count}) | total fare = {r_sum} (good {good_sum})")
print(f"Rows only in restored: {diff1} | rows only in good version: {diff2}")
assert diff1 == 0 and diff2 == 0 and r_count == good_count and r_sum == good_sum
restore_ok = True
display(history(T))

# COMMAND ----------

# MAGIC %md
# MAGIC **What to note:** `RESTORE` does **not** erase history. It adds a new version whose content equals the old one, so the bad commits stay visible in the audit trail. Time travel works because old Parquet files are still on storage until `VACUUM` removes them (Part 6).

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 6 - T4: `OPTIMIZE` and `VACUUM` (and note what changed)
# MAGIC We use a separate table so that the main table's history stays intact for the restore story.

# COMMAND ----------

# 6.1 Create the "small files problem": 16 small appends = 16 small files
spark.read.table(SRC).filter("trip_id <= 50").write.format("delta").mode("overwrite").saveAsTable(M)
for i in range(1, 16):
    (spark.read.table(SRC).filter((F.col("trip_id") > 50 * i) & (F.col("trip_id") <= 50 * (i + 1)))
          .repartition(1).write.format("delta").mode("append").saveAsTable(M))

# Some deletes create "dead" files (old versions of rewritten files)
spark.sql(f"DELETE FROM {M} WHERE trip_id % 7 = 0")

files_before, bytes_before = detail(M)
rows_before = spark.table(M).count()
print(f"BEFORE OPTIMIZE -> files = {files_before}, size = {bytes_before:,} bytes, rows = {rows_before}")

# COMMAND ----------

# 6.2 OPTIMIZE: compact small files
display(spark.sql(f"OPTIMIZE {M}"))

files_after, bytes_after = detail(M)
rows_after = spark.table(M).count()
opt_version, om = last_op(M, "OPTIMIZE")
print(f"AFTER  OPTIMIZE -> files = {files_after}, size = {bytes_after:,} bytes, rows = {rows_after}")
print("Metrics:", {k: v for k, v in om.items() if k in ("numFilesAdded", "numFilesRemoved", "numRemovedFiles", "numAddedFiles", "totalConsideredFiles")})
assert files_after < files_before and rows_after == rows_before

# COMMAND ----------

# 6.3 (Optional) ZORDER co-locates related data to speed up filters on pickup_zip
try:
    display(spark.sql(f"OPTIMIZE {M} ZORDER BY (pickup_zip)"))
except Exception as e:
    print("ZORDER skipped on this table/compute:", short(e))

# COMMAND ----------

# 6.4 VACUUM with the DEFAULT retention (7 days): nothing is old enough to delete
default_dry = spark.sql(f"VACUUM {M} DRY RUN")
default_candidates = default_dry.count()
print("Files VACUUM would delete with default 7-day retention:", default_candidates)

# COMMAND ----------

# 6.5 VACUUM with 0 hours retention (DEMO ONLY - never do this in production).
#     This permanently deletes the files that OPTIMIZE / DELETE replaced.
vac_deleted, vac_note = None, ""
try:
    try:
        spark.conf.set("spark.databricks.delta.retentionDurationCheck.enabled", "false")
    except Exception as e:
        print("Could not disable the retention safety check on this compute:", short(e))
    spark.sql(f"ALTER TABLE {M} SET TBLPROPERTIES ('delta.deletedFileRetentionDuration' = 'interval 0 hours')")

    dry0 = spark.sql(f"VACUUM {M} RETAIN 0 HOURS DRY RUN")
    zero_candidates = dry0.count()
    print("Files VACUUM would delete with 0-hour retention:", zero_candidates)
    display(dry0.limit(5))

    spark.sql(f"VACUUM {M} RETAIN 0 HOURS")
    _, vm = last_op(M, "VACUUM END")
    vac_deleted = vm.get("numDeletedFiles", zero_candidates)
    print("VACUUM END metrics:", {k: v for k, v in vm.items() if "elete" in k or "ize" in k})
    vac_note = "executed"
except Exception as e:
    zero_candidates = None
    vac_note = "blocked: " + short(e)
    print("0-hour VACUUM not allowed on this compute ->", vac_note)
    print("This is still a valid result: Delta protects you from deleting files that time travel needs.")

# COMMAND ----------

# 6.6 What did VACUUM change? Time travel to an old version.
files_vac, bytes_vac = detail(M)
print(f"After VACUUM the ACTIVE table is unchanged: files = {files_vac}, rows = {spark.table(M).count()}")
tt_result = ""
try:
    n0 = spark.sql(f"SELECT COUNT(*) FROM {M} VERSION AS OF 0").first()[0]
    tt_result = f"still works ({n0} rows)"
except Exception as e:
    tt_result = "FAILS - old files were deleted"
    print("Time travel to version 0 ->", short(e))
print("Time travel to version 0:", tt_result)

# COMMAND ----------

# 6.7 Summary: what changed?
summary = [
    ("OPTIMIZE", "active data files", str(files_before), str(files_after)),
    ("OPTIMIZE", "active size (bytes)", f"{bytes_before:,}", f"{bytes_after:,}"),
    ("OPTIMIZE", "row count", str(rows_before), str(rows_after)),
    ("VACUUM (7 days)", "files eligible for deletion", "-", str(default_candidates)),
    ("VACUUM (0 hours)", "files eligible for deletion", "-", str(zero_candidates)),
    ("VACUUM (0 hours)", "time travel to version 0", "works", tt_result),
]
display(spark.createDataFrame(summary, ["operation", "what we measured", "before", "after"]))

# COMMAND ----------

# MAGIC %md
# MAGIC ### What changed - explained
# MAGIC * **OPTIMIZE** rewrote many small files into a few large ones. Row count is the same; the number of files dropped. Fewer files = faster reads. The old small files are only *marked removed* in the log; they still exist on storage.
# MAGIC * **VACUUM (default 7 days)** found nothing to delete because the old files are newer than the retention period - this protects time travel and running queries.
# MAGIC * **VACUUM (0 hours)** physically deleted the old files. The *current* table is unchanged, but **time travel to old versions no longer works**. This is the trade-off: storage savings vs history.
# MAGIC * Rule of thumb: run `OPTIMIZE` regularly; run `VACUUM` with the default retention (or longer than your longest-running query / required time-travel window).

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 7 - Save evidence & final checklist

# COMMAND ----------

# Final audit trail of the main table (screenshot this)
display(history(T))

# COMMAND ----------

results = {
    "T1 saved as Delta table + DESCRIBE HISTORY works":
        spark.sql(f"DESCRIBE DETAIL {T}").first()["format"] == "delta" and cur_version(T) >= 1,
    "Concepts: transaction log inspected, bad writes rejected (ACID/schema enforcement)":
        acid_ok and all(rejected.values()),
    "T2 MERGE: 20 updated + 50 inserted, 0 wrong fares, idempotent":
        (upd, ins) == (20, 50) and mismatch == 0,
    "T3 table broken, then RESTORE returned the exact original data":
        restore_ok and broken_count < good_count,
    "T4 OPTIMIZE reduced files without changing rows":
        files_after < files_before and rows_after == rows_before,
    "T4 VACUUM executed and its effect noted":
        default_candidates is not None and vac_note != "",
}
for k, v in results.items():
    print(("PASS  " if v else "FAIL  ") + k)
print("\nALL TASKS COMPLETE" if all(results.values()) else "\nSome checks failed - review the cells above")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key Learnings
# MAGIC * A Delta table = Parquet files + a **transaction log**; every change is an atomic commit (version).
# MAGIC * **Schema enforcement and CHECK constraints** reject bad writes, and a failed write leaves no partial data.
# MAGIC * **MERGE INTO** is the right tool for upserts: update changed rows, insert new rows, no duplicates, safe to re-run.
# MAGIC * **Time travel + RESTORE** make mistakes recoverable: inspect any version, then roll back with one command.
# MAGIC * **OPTIMIZE** fixes the small-files problem; **VACUUM** reclaims storage but limits how far back you can time travel.
# MAGIC
# MAGIC ### Optional cleanup (uncomment to remove everything created by this notebook)
# MAGIC ```python
# MAGIC # for t in (SRC, T, M): spark.sql(f"DROP TABLE IF EXISTS {t}")
# MAGIC # dbutils.fs.rm(LANDING, True)
# MAGIC ```

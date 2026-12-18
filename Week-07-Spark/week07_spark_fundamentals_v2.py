# Databricks notebook source
# MAGIC %md
# MAGIC # Week-07: Spark Fundamentals - PySpark on NYC Taxi Data
# MAGIC **Celebal Technologies - Intern Program** | Databricks Free Edition (Serverless)
# MAGIC
# MAGIC ## Requirement -> Where it is covered
# MAGIC | # | Requirement | Section |
# MAGIC |---|---|---|
# MAGIC | R1 | Concepts: driver/executors, lazy evaluation, transformations vs actions, partitions, shuffle | Parts 0, 2, 3 |
# MAGIC | R2 | Read taxi data into a DataFrame and check the schema | Part 1 |
# MAGIC | R3 | 10 exercises: select, filter, groupBy, join | Part 5 |
# MAGIC | R4 | Top-N per group with a window function | Part 6 |
# MAGIC | R5 | `explain()` on a join and point out the shuffle | Part 7 |
# MAGIC
# MAGIC **Dataset:** `samples.nyctaxi.trips` (built into every Databricks workspace).
# MAGIC The last cell prints a pass/fail checklist for R1-R5.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 0 - Core Concepts (R1)
# MAGIC
# MAGIC ```
# MAGIC            +-----------------------------+
# MAGIC  notebook ->|  DRIVER  (plans, schedules) |
# MAGIC            +--------------+--------------+
# MAGIC                           | tasks
# MAGIC          +----------------+----------------+
# MAGIC     +----v----+      +----v----+      +----v----+
# MAGIC     |EXECUTOR |      |EXECUTOR |      |EXECUTOR |   each runs tasks on partitions
# MAGIC     | P1  P2  |      | P3  P4  |      | P5  P6  |
# MAGIC     +---------+      +---------+      +---------+
# MAGIC ```
# MAGIC
# MAGIC | Concept | Explanation | Example in this notebook |
# MAGIC |---|---|---|
# MAGIC | **Driver** | Runs your code, builds the logical/physical plan (DAG), schedules tasks | the notebook cells |
# MAGIC | **Executor** | Runs tasks on partitions in parallel, holds data in memory | cluster workers (managed for you on serverless) |
# MAGIC | **Transformation** | Defines a new DataFrame. **Lazy**, returns instantly | `select`, `filter`, `withColumn`, `groupBy().agg()`, `join` |
# MAGIC | **Action** | Triggers execution of the whole plan | `count`, `show`, `display`, `collect`, `write` |
# MAGIC | **Lazy evaluation** | Spark records the plan, optimizes it (Catalyst), runs only on an action | Part 2 timing demo |
# MAGIC | **Partition** | Chunk of data; 1 partition = 1 task | Part 3 |
# MAGIC | **Narrow transformation** | No data movement between partitions | `select`, `filter` |
# MAGIC | **Wide transformation (shuffle)** | Rows are redistributed over the network by key; costly. Appears as `Exchange` in the plan | `groupBy`, `join`, `Window`, `orderBy`, `repartition` |
# MAGIC
# MAGIC > Free Edition runs **serverless**: you cannot pick executors, and `sparkContext`/RDD APIs and `cache()` are not available. Everything below uses the DataFrame API and query plans, which is the recommended approach anyway.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 1 - Read taxi data and check the schema (R2)

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window
import time, io, contextlib

SOURCE_TABLE = "samples.nyctaxi.trips"
try:
    df = spark.read.table(SOURCE_TABLE)
except Exception as e:
    raise RuntimeError(f"Cannot read {SOURCE_TABLE}. Upload a taxi CSV to a Volume and use the CSV cell below. Error: {e}")

print("Source table:", SOURCE_TABLE)

# COMMAND ----------

# 1a. Schema check
df.printSchema()
print("Columns:", df.columns)

# COMMAND ----------

# 1b. Programmatic schema validation - fails loudly if a needed column/type is missing
expected = {
    "tpep_pickup_datetime": "timestamp",
    "tpep_dropoff_datetime": "timestamp",
    "trip_distance": "double",
    "fare_amount": "double",
    "pickup_zip": "int",
    "dropoff_zip": "int",
}
actual = dict(df.dtypes)
schema_ok = True
for col, typ in expected.items():
    status = "OK " if actual.get(col) == typ else "CHECK"
    if actual.get(col) is None:
        status, schema_ok = "MISSING", False
    print(f"{status:8} {col:25} expected={typ:10} actual={actual.get(col)}")
assert schema_ok, "A required column is missing"

# COMMAND ----------

# 1c. Peek at data + size (display/count are ACTIONS)
display(df.limit(10))
total_rows = df.count()
print("Total rows:", total_rows)

# COMMAND ----------

# 1d. Data-quality profile: nulls per column and basic stats
null_counts = df.select([F.sum(F.col(c).isNull().cast("int")).alias(c) for c in df.columns])
display(null_counts)
display(df.select("trip_distance", "fare_amount").describe())

# COMMAND ----------

# MAGIC %md
# MAGIC ### Optional: read your own CSV with an explicit schema
# MAGIC Create a Volume (Catalog -> your schema -> Create -> Volume), upload the CSV, then:
# MAGIC ```python
# MAGIC from pyspark.sql.types import *
# MAGIC schema = StructType([
# MAGIC     StructField("tpep_pickup_datetime",  TimestampType()),
# MAGIC     StructField("tpep_dropoff_datetime", TimestampType()),
# MAGIC     StructField("trip_distance",         DoubleType()),
# MAGIC     StructField("fare_amount",           DoubleType()),
# MAGIC     StructField("pickup_zip",            IntegerType()),
# MAGIC     StructField("dropoff_zip",           IntegerType()),
# MAGIC ])
# MAGIC df = spark.read.option("header", True).schema(schema).csv("/Volumes/workspace/default/<volume>/<file>.csv")
# MAGIC ```
# MAGIC *Explicit schema is faster than `inferSchema` (no extra pass over the data) and safer.*

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 2 - Lazy evaluation and transformations vs actions (R1)

# COMMAND ----------

# Transformations only: returns almost instantly because NOTHING is executed
t0 = time.time()
lazy_df = (df.filter(F.col("fare_amount") > 10)
             .select("pickup_zip", "fare_amount", "trip_distance")
             .withColumn("fare_per_mile", F.col("fare_amount") / F.col("trip_distance")))
t_define = time.time() - t0
print(f"Defining 3 transformations took {t_define:.3f}s  -> no data was read")

# COMMAND ----------

# Action: now Spark reads data and runs the whole optimized plan
t0 = time.time()
n = lazy_df.count()
t_action = time.time() - t0
print(f"count() = {n:,}  took {t_action:.3f}s  -> work happened now")
print(f"Action was ~{t_action / max(t_define, 1e-6):.0f}x slower than defining the transformations")

# COMMAND ----------

# The plan Spark built lazily. Note Catalyst pushes the filter down and prunes unused columns.
lazy_df.explain(True)

# COMMAND ----------

# MAGIC %md
# MAGIC **Observation:** in the *Optimized Logical Plan* the filter sits next to the scan and only the 3 needed columns are read (column pruning + predicate pushdown). Spark could do this only because it waited for an action before running anything.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 3 - Partitions (R1)
# MAGIC `df.rdd.getNumPartitions()` is blocked on serverless, so partitions are inspected with `spark_partition_id()`.

# COMMAND ----------

part_df = (df.withColumn("partition_id", F.spark_partition_id())
             .groupBy("partition_id").count().orderBy("partition_id"))
display(part_df)
print("Partitions holding data:", part_df.count())

# COMMAND ----------

# repartition(n) = a full SHUFFLE that spreads rows evenly into n partitions
df_8 = df.repartition(8)
display(df_8.withColumn("partition_id", F.spark_partition_id())
            .groupBy("partition_id").count().orderBy("partition_id"))

# COMMAND ----------

# coalesce(n) = narrow, reduces partitions WITHOUT a full shuffle (compare the plans)
print("--- repartition(4) ---")
df.repartition(4).explain()
print("--- coalesce(4) ---")
df.coalesce(4).explain()

# COMMAND ----------

# MAGIC %md
# MAGIC **Observation:** `repartition` shows an `Exchange RoundRobinPartitioning` (shuffle). `coalesce` shows `Coalesce` with no `Exchange` (no shuffle).

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 4 - Base DataFrames for the exercises

# COMMAND ----------

trips = (df
    .withColumn("trip_minutes",
                (F.unix_timestamp("tpep_dropoff_datetime") - F.unix_timestamp("tpep_pickup_datetime")) / 60)
    .withColumn("pickup_hour", F.hour("tpep_pickup_datetime"))
    .withColumn("pickup_dow", F.date_format("tpep_pickup_datetime", "E")))

# Cleaned data used by most exercises
clean = trips.filter((F.col("fare_amount") > 0) &
                     (F.col("trip_distance") > 0) &
                     (F.col("trip_minutes") > 0) &
                     (F.col("trip_minutes") < 24 * 60))

# Small dimension table (lookup) for a real join: hour -> part of day
day_part = spark.createDataFrame(
    [(h, "Night" if h < 6 else "Morning" if h < 12 else "Afternoon" if h < 18 else "Evening")
     for h in range(24)],
    ["pickup_hour", "day_part"])
display(day_part.orderBy("pickup_hour"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 5 - 10 Exercises: select, filter, groupBy, join (R3)
# MAGIC
# MAGIC | Ex | Operation | Business question |
# MAGIC |---|---|---|
# MAGIC | 1 | select | Which columns do analysts need (renamed)? |
# MAGIC | 2 | select | What is the fare per mile and speed of each trip? |
# MAGIC | 3 | filter | How many invalid trips exist? |
# MAGIC | 4 | filter | Which morning-rush long expensive trips exist? |
# MAGIC | 5 | groupBy | Which zips have the most pickups? |
# MAGIC | 6 | groupBy | How do trips and fare change through the day? |
# MAGIC | 7 | groupBy | Which weekday earns the most revenue? |
# MAGIC | 8 | groupBy + filter | Which busy zips have the highest average fare? |
# MAGIC | 9 | join (broadcast dim) | How much revenue per part of day? |
# MAGIC | 10 | join (full outer) | Which zips receive more riders than they send? |

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 1 - `select`: choose and rename columns

# COMMAND ----------

ex1 = clean.select(
    F.col("tpep_pickup_datetime").alias("pickup_time"),
    F.col("pickup_zip"), F.col("dropoff_zip"),
    F.col("trip_distance").alias("miles"),
    F.col("fare_amount").alias("fare"))
display(ex1.limit(10))
assert ex1.columns == ["pickup_time", "pickup_zip", "dropoff_zip", "miles", "fare"]

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 2 - `select` with expressions: fare per mile and average speed

# COMMAND ----------

ex2 = clean.select(
    "pickup_zip", "fare_amount", "trip_distance", "trip_minutes",
    F.round(F.col("fare_amount") / F.col("trip_distance"), 2).alias("fare_per_mile"),
    F.round(F.col("trip_distance") / (F.col("trip_minutes") / 60), 1).alias("avg_mph"))
display(ex2.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 3 - `filter`: quantify invalid trips

# COMMAND ----------

n_all, n_clean = trips.count(), clean.count()
print(f"All trips    : {n_all:,}")
print(f"Valid trips  : {n_clean:,}")
print(f"Removed      : {n_all - n_clean:,} ({(n_all - n_clean) / n_all:.2%})")
assert n_clean <= n_all

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 4 - `filter` with multiple conditions: morning-rush long & expensive trips

# COMMAND ----------

ex4 = clean.filter(F.col("trip_distance").between(5, 30) &
                   (F.col("fare_amount") >= 30) &
                   F.col("pickup_hour").isin(6, 7, 8, 9))
print("Matching trips:", ex4.count())
display(ex4.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 5 - `groupBy`: pickups per zip

# COMMAND ----------

ex5 = (clean.groupBy("pickup_zip")
            .agg(F.count("*").alias("total_trips"))
            .orderBy(F.desc("total_trips")))
display(ex5.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 6 - `groupBy`: trips and average fare by hour

# COMMAND ----------

ex6 = (clean.groupBy("pickup_hour")
            .agg(F.count("*").alias("trips"),
                 F.round(F.avg("fare_amount"), 2).alias("avg_fare"),
                 F.round(F.avg("trip_distance"), 2).alias("avg_miles"))
            .orderBy("pickup_hour"))
display(ex6)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 7 - `groupBy` with multiple aggregations: by weekday

# COMMAND ----------

ex7 = (clean.groupBy("pickup_dow")
            .agg(F.count("*").alias("trips"),
                 F.round(F.sum("fare_amount"), 2).alias("total_revenue"),
                 F.round(F.avg("trip_distance"), 2).alias("avg_miles"),
                 F.round(F.max("fare_amount"), 2).alias("max_fare"))
            .orderBy(F.desc("total_revenue")))
display(ex7)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 8 - `groupBy` + `filter` (SQL HAVING): busy zips only

# COMMAND ----------

ex8 = (clean.groupBy("pickup_zip")
            .agg(F.count("*").alias("trips"),
                 F.round(F.avg("fare_amount"), 2).alias("avg_fare"))
            .filter(F.col("trips") >= 100)
            .orderBy(F.desc("avg_fare")))
display(ex8.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 9 - `join` with a small dimension table (broadcast): revenue by part of day

# COMMAND ----------

ex9 = (clean.join(F.broadcast(day_part), on="pickup_hour", how="inner")
            .groupBy("day_part")
            .agg(F.count("*").alias("trips"),
                 F.round(F.sum("fare_amount"), 2).alias("revenue"),
                 F.round(F.avg("fare_amount"), 2).alias("avg_fare"))
            .orderBy(F.desc("revenue")))
display(ex9)
# A join must not lose or duplicate rows against a 1:1 lookup
assert ex9.agg(F.sum("trips")).first()[0] == n_clean, "Join changed the row count!"
print("Row-count check passed: join preserved all", f"{n_clean:,}", "trips")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Exercise 10 - `join` (full outer) of two aggregates: pickups vs dropoffs per zip

# COMMAND ----------

pickups  = clean.groupBy(F.col("pickup_zip").alias("zip")).agg(F.count("*").alias("pickups"))
dropoffs = clean.groupBy(F.col("dropoff_zip").alias("zip")).agg(F.count("*").alias("dropoffs"))

ex10 = (pickups.join(dropoffs, on="zip", how="full")
               .fillna(0, subset=["pickups", "dropoffs"])
               .withColumn("net_flow", F.col("dropoffs") - F.col("pickups"))
               .orderBy(F.desc("net_flow")))
display(ex10.limit(10))
# net_flow > 0 : more riders arrive than leave

# COMMAND ----------

# Bonus: other join types on the same data
print("Zips that appear only as a DROPOFF (left_anti):",
      dropoffs.join(pickups, "zip", "left_anti").count())
print("Zips that appear only as a PICKUP  (left_anti):",
      pickups.join(dropoffs, "zip", "left_anti").count())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 6 - Top-N per group with a window function (R4)
# MAGIC **Question:** for each pickup hour, which are the top 3 zips by number of trips?
# MAGIC
# MAGIC 1. Aggregate trips per (hour, zip)
# MAGIC 2. `Window.partitionBy("pickup_hour").orderBy(desc("trips"))`
# MAGIC 3. `row_number()` over the window, keep `rank <= 3`

# COMMAND ----------

N = 3
hourly_zip = clean.groupBy("pickup_hour", "pickup_zip").agg(F.count("*").alias("trips"))
w = Window.partitionBy("pickup_hour").orderBy(F.desc("trips"), F.asc("pickup_zip"))  # zip = tie-breaker

top_n_per_hour = (hourly_zip
                  .withColumn("rank", F.row_number().over(w))
                  .filter(F.col("rank") <= N)
                  .orderBy("pickup_hour", "rank"))
display(top_n_per_hour)

# COMMAND ----------

# Self-check: no hour has more than N rows, ranks start at 1
check = top_n_per_hour.groupBy("pickup_hour").agg(F.count("*").alias("c"), F.min("rank").alias("min_rank"))
assert check.filter(F.col("c") > N).count() == 0, "More than N rows in a group"
assert check.filter(F.col("min_rank") != 1).count() == 0, "Rank must start at 1"
print(f"Top-{N} per hour verified for {check.count()} hours")

# COMMAND ----------

# row_number vs rank vs dense_rank on real data (top fares inside one zip, ties are visible)
sample_zip = ex5.first()["pickup_zip"]
w2 = Window.partitionBy("pickup_zip").orderBy(F.desc("fare_amount"))
cmp = (clean.filter(F.col("pickup_zip") == sample_zip)
            .select("pickup_zip", "fare_amount")
            .withColumn("row_number", F.row_number().over(w2))
            .withColumn("rank", F.rank().over(w2))
            .withColumn("dense_rank", F.dense_rank().over(w2))
            .orderBy("row_number"))
display(cmp.limit(15))

# COMMAND ----------

# Second Top-N use case: top 3 highest-fare trips inside every zip
top3_fares = (clean.withColumn("fare_rank", F.dense_rank().over(w2))
                   .filter(F.col("fare_rank") <= 3)
                   .select("pickup_zip", "fare_amount", "trip_distance", "fare_rank")
                   .orderBy("pickup_zip", "fare_rank"))
display(top3_fares.limit(30))

# COMMAND ----------

# MAGIC %md
# MAGIC **row_number vs rank vs dense_rank** (fares 50, 50, 40): `row_number` = 1,2,3 | `rank` = 1,1,3 | `dense_rank` = 1,1,2.
# MAGIC Use `row_number` for exactly N rows per group, `dense_rank`/`rank` when ties should all be kept.
# MAGIC
# MAGIC A window with `partitionBy` also needs a shuffle: look for `Exchange hashpartitioning(pickup_hour...)` in the next cell.

# COMMAND ----------

top_n_per_hour.explain()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 7 - `explain()` on a join and pointing out the shuffle (R5)

# COMMAND ----------

# Helper: capture explain() text so we can analyse it programmatically
def plan_text(dataframe, mode=None):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dataframe.explain(mode) if mode else dataframe.explain()
    return buf.getvalue()

def count_ops(plan):
    return {"Exchange (shuffle)": plan.count("Exchange"),
            "BroadcastExchange": plan.count("BroadcastExchange"),
            "SortMergeJoin": plan.count("SortMergeJoin"),
            "BroadcastHashJoin": plan.count("BroadcastHashJoin")}

# Big-to-big join: trips joined with per-zip statistics
zip_stats = (clean.groupBy("pickup_zip")
                  .agg(F.round(F.avg("fare_amount"), 2).alias("zip_avg_fare"),
                       F.count("*").alias("zip_trips")))

# MERGE hint forces a sort-merge join so the shuffle is clearly visible
smj = clean.join(zip_stats.hint("merge"), on="pickup_zip", how="inner")
smj.explain()

# COMMAND ----------

# Same plan in the more readable "formatted" layout
smj.explain("formatted")

# COMMAND ----------

# MAGIC %md
# MAGIC ### How to read the plan - where the shuffle is
# MAGIC ```
# MAGIC SortMergeJoin [pickup_zip], [pickup_zip]               <- join strategy
# MAGIC   :- Sort [pickup_zip ASC]
# MAGIC   :  +- Exchange hashpartitioning(pickup_zip, N)       <- SHUFFLE #1  (big trips table)
# MAGIC   :     +- Filter ... Scan samples.nyctaxi.trips
# MAGIC   +- Sort [pickup_zip ASC]
# MAGIC      +- Exchange hashpartitioning(pickup_zip, N)       <- SHUFFLE #2  (zip_stats)
# MAGIC         +- HashAggregate (final)
# MAGIC            +- Exchange hashpartitioning(pickup_zip, N) <- SHUFFLE #3  (from the groupBy inside zip_stats)
# MAGIC ```
# MAGIC * **`Exchange hashpartitioning(pickup_zip, ...)`** is the shuffle: every row is hashed on the join key and sent across the network so equal keys land in the same partition.
# MAGIC * Both sides are shuffled **and sorted** before merging, so joins of two large tables are expensive.
# MAGIC * `groupBy` adds its own `Exchange` (`HashAggregate -> Exchange -> HashAggregate`).
# MAGIC * `AdaptiveSparkPlan isFinalPlan=false` means Adaptive Query Execution (AQE) may still adjust partition counts at runtime.

# COMMAND ----------

# Compare: BROADCAST join - the small side is copied to every executor, so the BIG side is not shuffled
bhj = clean.join(F.broadcast(zip_stats), on="pickup_zip", how="inner")
bhj.explain()

# COMMAND ----------

# Evidence table: operator counts in both plans
smj_ops = count_ops(plan_text(smj))
bhj_ops = count_ops(plan_text(bhj))
cmp_ops = spark.createDataFrame(
    [(k, smj_ops[k], bhj_ops[k]) for k in smj_ops],
    ["operator", "sort_merge_join", "broadcast_join"])
display(cmp_ops)
assert smj_ops["Exchange (shuffle)"] > bhj_ops["Exchange (shuffle)"], "Sort-merge plan should have more shuffles than broadcast plan"
assert smj_ops["SortMergeJoin"] >= 1 and bhj_ops["BroadcastHashJoin"] >= 1, "Join strategies not as expected"

# COMMAND ----------

# Runtime comparison of both strategies (actions trigger the work)
def timed(dataframe, label):
    t0 = time.time(); n = dataframe.count(); t = time.time() - t0
    print(f"{label:22} rows={n:,}  time={t:.2f}s")
    return t

t_smj = timed(smj, "Sort-merge join")
t_bhj = timed(bhj, "Broadcast join")
print("(Timings vary on shared serverless compute; the plan difference is what matters.)")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Shuffle summary
# MAGIC | | Sort-merge join | Broadcast join |
# MAGIC |---|---|---|
# MAGIC | Big table shuffled? | **Yes** (`Exchange hashpartitioning`) | **No** |
# MAGIC | Small table | shuffled + sorted | copied to all executors (`BroadcastExchange`) |
# MAGIC | Use when | both tables large | one table small (default limit ~10 MB, larger with AQE) |
# MAGIC
# MAGIC **How to reduce shuffle cost:** filter and select early, aggregate before joining, broadcast small tables, avoid unnecessary `orderBy`/`repartition`.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 8 - Save outputs

# COMMAND ----------

top_n_per_hour.write.mode("overwrite").saveAsTable("week07_top3_zip_per_hour")
ex7.write.mode("overwrite").saveAsTable("week07_revenue_by_weekday")
display(spark.sql("SELECT * FROM week07_top3_zip_per_hour ORDER BY pickup_hour, rank LIMIT 10"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Part 9 - Requirements checklist (auto-verified)

# COMMAND ----------

results = {
    "R1 concepts demonstrated (lazy vs action timing, partitions, shuffle)": t_action > t_define and part_df.count() >= 1,
    "R2 data read + schema validated":                                       schema_ok and total_rows > 0,
    "R3 10 exercises (select/filter/groupBy/join) executed":                 all(x is not None for x in [ex1, ex2, ex4, ex5, ex6, ex7, ex8, ex9, ex10]) and n_clean > 0,
    "R4 top-N per group via window function verified":                       check.filter(F.col("c") > N).count() == 0,
    "R5 explain() shows shuffle (Exchange) in the join plan":                smj_ops["Exchange (shuffle)"] >= 1,
}
for k, v in results.items():
    print(("PASS  " if v else "FAIL  ") + k)
print("\nALL REQUIREMENTS MET" if all(results.values()) else "\nSome checks failed - review above")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key Learnings
# MAGIC * **Driver** plans, **executors** run tasks on partitions in parallel.
# MAGIC * **Transformations are lazy**; **actions trigger execution**, which lets Catalyst optimize the full plan (filter pushdown, column pruning).
# MAGIC * **Narrow** ops (`select`, `filter`, `coalesce`) avoid shuffle; **wide** ops (`groupBy`, `join`, `Window`, `repartition`) produce an **`Exchange`**.
# MAGIC * Window functions solve **top-N per group** cleanly (`row_number` for exact N, `dense_rank` to keep ties).
# MAGIC * A **broadcast join** removes the shuffle of the large table when the other side is small.

# Week-07: Spark Fundamentals - PySpark on Databricks Free Edition

**Program:** Celebal Technologies - Intern Program  |  **Topic:** Spark Fundamentals
**Platform:** Databricks Free Edition (serverless compute, Photon engine)  |  **Language:** PySpark
**Dataset:** `samples.nyctaxi.trips` (built-in NYC taxi sample, 21,932 rows)

---

## 1. Objective

Build a PySpark notebook that demonstrates core Spark ideas and transformations:

| # | Requirement | Where in the notebook | Status |
|---|---|---|---|
| R1 | Concepts: driver/executors, lazy evaluation, transformations vs actions, partitions, shuffle | Parts 0, 2, 3 | Done |
| R2 | Read taxi data into a DataFrame and check the schema | Part 1 | Done |
| R3 | 10 exercises using select, filter, groupBy, join | Part 5 | Done |
| R4 | Top-N per group with a window function | Part 6 | Done |
| R5 | `explain()` on a join and point out the shuffle | Part 7 | Done |

The final cell of the notebook prints an automatic checklist. In my run it printed **PASS for R1-R5 and "ALL REQUIREMENTS MET"**.

## 2. Project files

| File | Description |
|---|---|
| `week07_spark_fundamentals_v2.py` | Databricks notebook source (import into the workspace) |
| `spark_notebook_executed.ipynb` | Executed notebook with all outputs |
| `README.md` | This report |

## 3. How to run

1. Log in to Databricks Free Edition.
2. **Workspace -> your folder -> ⋮ -> Import**, then upload `week07_spark_fundamentals_v2.py` (or the `.ipynb`).
3. Select **Serverless** compute (top right).
4. Click **Run all** (or `Shift + Enter` cell by cell).
5. Check that the last cell prints `ALL REQUIREMENTS MET`.

No data upload is needed because the notebook reads `samples.nyctaxi.trips`. An optional CSV route with an explicit schema is described in Part 1.

---

## 4. What I did and what I observed

### Part 1 - Read data and check the schema (R2)
- Read the table with `spark.read.table("samples.nyctaxi.trips")`.
- Schema: 6 columns - `tpep_pickup_datetime` (timestamp), `tpep_dropoff_datetime` (timestamp), `trip_distance` (double), `fare_amount` (double), `pickup_zip` (int), `dropoff_zip` (int).
- A programmatic check confirmed all 6 expected columns and types.
- **21,932 rows, 0 nulls in every column.**
- `describe()`: mean distance 2.85 miles, mean fare $12.35, max fare $275. The minimum fare was **-$8.00**, which is a data-quality problem and is handled in Part 5.

### Part 2 - Lazy evaluation, transformations vs actions (R1)
| Step | Result |
|---|---|
| Define `filter + select + withColumn` (transformations) | **0.001 s**, no data read |
| `count()` (action) on the same chain | **0.334 s**, returned 9,303 rows |
| Ratio | the action was about **392x** slower than defining the transformations |

`explain(True)` showed that Catalyst **pushed the filter down** into the scan (`fare_amount > 10.0`, plus a not-null check) and **pruned columns**: the scan read only `trip_distance`, `fare_amount` and `pickup_zip` out of 6 columns. Spark could do this only because it waited for an action before running anything.

### Part 3 - Partitions (R1)
- The source table sits in **1 partition** (all 21,932 rows in partition 0). The table is small, so there is no parallelism by default.
- `repartition(8)` spread the rows evenly: **2,741-2,742 rows per partition**. The plan showed `RoundRobinPartitioning(4)` inside a shuffle stage for `repartition(4)`, so it **shuffles**.
- `coalesce(4)` showed only a `Coalesce 4` node, so it **does not shuffle**.

### Part 5 - 10 exercises (R3)
Data cleaning (Exercise 3): removed non-positive fares/distances/durations and trips over 24 hours. **21,932 -> 21,847 rows (85 removed, 0.39%).**

| Ex | Operation | Result |
|---|---|---|
| 1 | `select` + alias | Renamed columns (`pickup_time`, `miles`, `fare`) and asserted the column list |
| 2 | `select` with expressions | Computed `fare_per_mile` and `avg_mph` (first trip: $5.71/mile, 9.0 mph) |
| 3 | `filter` | 85 invalid trips removed (0.39%) |
| 4 | `filter` (multi-condition) | **182** morning-rush trips of 5-30 miles with fare >= $30 |
| 5 | `groupBy` | Busiest pickup zip is **10001 with 1,227 trips**, then 10003 (1,180) and 10011 (1,128) |
| 6 | `groupBy` by hour | Peak hour is **18:00 with 1,450 trips**. Quietest hour is 05:00 with 218 trips |
| 7 | `groupBy` multi-agg by weekday | **Friday earns the most: $44,620.01** (3,552 trips). Tuesday is lowest at $34,134.50 |
| 8 | `groupBy` + `filter` (HAVING) | Among zips with 100+ trips, **11422 has the highest average fare ($45.23)**, then 11371 ($30.63) |
| 9 | `join` with a broadcast lookup (hour -> part of day) | Revenue: Evening $90,696.00, Afternoon $81,116.01, Morning $63,370.00, Night $33,840.02. Row count preserved (21,847) |
| 10 | `join` (full outer) of two aggregates | Zip **10199** receives the most net riders (632 dropoffs vs 494 pickups, +138) |

Other findings:
- **Night trips have the highest average fare ($13.41)** despite the fewest trips (2,523). Average trip distance peaks at 4-5 AM (about 4.2-4.3 miles).
- The two highest-fare zips (11422 and 11371) are in Queens and are probably airport-related. That is my inference from the zip codes, not something the data states.
- `left_anti` joins found **80 zips that appear only as a dropoff** and **1 zip that appears only as a pickup**.

### Part 6 - Top-N per group with a window function (R4)
- Task: top 3 pickup zips per hour using `Window.partitionBy("pickup_hour").orderBy(desc("trips"), asc("pickup_zip"))` with `row_number()`, keeping rank <= 3. The zip code is a tie-breaker so the result is deterministic.
- An assertion confirmed **24 hours, at most 3 rows each, rank starting at 1**.
- Patterns found: midnight to 3 AM is led by 10003/10002; daytime hours are often led by **10021** (9, 10, 12, 14 and 15 o'clock, e.g. 78 trips at 15:00); evening is led by 10011, 10001 and 10003. The overall peak is zip 10001 at 20:00 with 90 trips.
- **row_number vs rank vs dense_rank on real data (zip 10001):** the top fare is $54.00 (rank 1). Then **12 trips tie at $52.00**. `row_number` gives them 2 to 13, `rank` gives all of them 2 and then jumps to **14**, and `dense_rank` gives all of them 2 and then continues with **3**.
- The window plan runs a `PhotonWindow` over `PhotonTopK`, which is how Spark evaluates "top-N per group".

### Part 7 - `explain()` on a join and the shuffle (R5)
Joined `clean` trips with per-zip statistics (`zip_stats`) two ways:

| | Sort-merge join (`hint("merge")`) | Broadcast join |
|---|---|---|
| Join node in plan | `SortMergeJoin [pickup_zip]` | `PhotonBroadcastHashJoin ... BuildRight` |
| Shuffle of the big trips table | **Yes:** `PhotonShuffleExchangeSink hashpartitioning(pickup_zip, 16)` | **No** (trips are scanned and joined directly) |
| Other shuffles | `zip_stats` groupBy shuffle on `pickup_zip` | groupBy shuffle on `pickup_zip` + a `SinglePartition` broadcast exchange for the small side |
| `hashpartitioning` count in plan | 2 | 1 |
| Sort before join | Yes (`PhotonSort` on both sides) | No |
| Runtime (`count()`) | 1.02 s | 0.65 s |
| Rows returned | 21,847 | 21,847 |

**Where the shuffle is:** in the sort-merge plan, `hashpartitioning(pickup_zip#…, 16)` hashes each trip by the join key and sends it across the network so equal zips meet in the same partition. This is the shuffle. In the broadcast plan the small table is copied to all executors, so the big side is not shuffled.

**Reading Photon plans:** on this engine the shuffle appears as `PhotonShuffleExchangeSink/Source`, not the classic `Exchange` text. Because both plans contain those words, counting "Exchange" gave 4 in both. I changed the assertion to compare `hashpartitioning` counts instead (2 vs 1), which separates the two plans correctly. The two join strategies themselves are confirmed by `SortMergeJoin` appearing only in the first plan and `BroadcastHashJoin` only in the second.

### Part 8 - Saved outputs
Wrote two managed tables: `week07_top3_zip_per_hour` and `week07_revenue_by_weekday`.

---

## 5. Key learnings

1. **Driver vs executors:** the driver plans and schedules; executors run tasks on partitions in parallel.
2. **Lazy evaluation matters:** defining transformations cost 0.001 s, the action cost 0.334 s. Waiting lets Catalyst push filters down and read only the columns needed.
3. **Partitions control parallelism:** a small table can sit in one partition. `repartition` redistributes (shuffle), `coalesce` only merges (no shuffle).
4. **Wide transformations shuffle:** `groupBy`, `join`, `Window` and `repartition` move data across the cluster. `select` and `filter` do not.
5. **Window functions solve top-N per group** without self-joins. Use `row_number` for exactly N rows and `dense_rank` or `rank` when ties should be kept. The tie example (12 trips at $52) showed the difference clearly.
6. **Join strategy changes the cost:** broadcasting the small side avoided shuffling the large table and ran faster in this test (0.65 s vs 1.02 s).
7. **Always validate data:** a -$8 fare existed in the raw data, so cleaning before aggregating was necessary.

## 6. Challenges and notes

- **Serverless limits:** `df.rdd`, `sparkContext` and `cache()` are not available, so I inspected partitions with `spark_partition_id()` and used query plans for the concepts.
- **Photon plan names:** shuffles show as `PhotonShuffleExchange…` and the plans start with `AdaptiveSparkPlan isFinalPlan=false`, meaning Adaptive Query Execution may adjust partition counts at runtime.
- **Timing is noisy:** the 1.02 s vs 0.65 s difference comes from a small dataset on shared compute. The plan difference is the reliable evidence, not the stopwatch.
- **Small data:** 21,932 rows is too small to show large speedups, but the plans and results are the same as on big data.

## 7. Conclusion

All five requirements were met and verified in the executed notebook: schema validated, 10 exercises completed with checks, top-3 zips per hour computed with a window function, and the shuffle identified and compared between a sort-merge join and a broadcast join.

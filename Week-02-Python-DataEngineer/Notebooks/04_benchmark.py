# Databricks notebook source
# BASELINE TABLE
spark.sql("""
CREATE OR REPLACE TABLE workspace.silver.trips_baseline
AS SELECT * FROM workspace.silver.yellow_trips
""")

# PARTITIONED TABLE
spark.sql("""
CREATE OR REPLACE TABLE workspace.silver.trips_partitioned
USING DELTA
PARTITIONED BY (pickup_month)
AS SELECT * FROM workspace.silver.yellow_trips
""")

# CLUSTERED TABLE
spark.sql("""
CREATE OR REPLACE TABLE workspace.silver.trips_clustered
CLUSTER BY (pickup_date, PULocationID)
AS SELECT * FROM workspace.silver.yellow_trips
""")

# ZORDER TABLE
spark.sql("""
CREATE OR REPLACE TABLE workspace.silver.trips_zorder
AS SELECT * FROM workspace.silver.yellow_trips
""")

spark.sql("""
OPTIMIZE workspace.silver.trips_zorder
ZORDER BY (pickup_date, PULocationID)
""")

print("Benchmark tables created!")

# COMMAND ----------

import time
import pandas as pd

tables = {
    "baseline": "workspace.silver.trips_baseline",
    "partitioned": "workspace.silver.trips_partitioned",
    "clustered": "workspace.silver.trips_clustered",
    "zorder": "workspace.silver.trips_zorder"
}

queries = {
    "Q1_count_by_month":
        "SELECT pickup_month, COUNT(*) FROM {t} GROUP BY pickup_month",

    "Q2_filter_one_day":
        "SELECT COUNT(*), AVG(fare_amount) FROM {t} WHERE pickup_date = '2024-03-15'",

    "Q3_top_zones":
        "SELECT PULocationID, COUNT(*) c FROM {t} GROUP BY PULocationID ORDER BY c DESC LIMIT 10",

    "Q4_hourly_tip":
        "SELECT pickup_hour, AVG(tip_amount) FROM {t} WHERE payment_type=1 GROUP BY pickup_hour",

    "Q5_long_trips":
        "SELECT * FROM {t} WHERE trip_distance > 30 AND pickup_date BETWEEN '2024-02-01' AND '2024-02-29'"
}

results = []

for table_name, table_path in tables.items():
    for query_name, query in queries.items():

        times = []

        for i in range(3):
            start = time.time()

            spark.sql(query.format(t=table_path)).count()

            end = time.time()
            times.append(end - start)

        results.append({
            "table": table_name,
            "query": query_name,
            "min_seconds": round(min(times), 2),
            "median_seconds": round(sorted(times)[1], 2)
        })

res = pd.DataFrame(results)

display(res)

print("Benchmarking completed!")

# COMMAND ----------

spark.createDataFrame(res).write.format("delta").mode(
    "overwrite"
).saveAsTable("workspace.gold.benchmark_results")

print("Benchmark results saved successfully!")

# COMMAND ----------

spark.sql("""
DESCRIBE DETAIL workspace.silver.yellow_trips
""").show(truncate=False)
# Databricks notebook source
from pyspark.sql import functions as F
import glob

# COMMAND ----------

import glob

files = sorted(
    glob.glob("/Volumes/workspace/raw/landing/*.parquet")
)

print(files)

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA IF NOT EXISTS workspace.bronze;
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS workspace.silver;
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS workspace.gold;

# COMMAND ----------

from pyspark.sql import functions as F

for i, f in enumerate(files):

    df = spark.read.parquet(f)

    df = df.select(
        F.col("VendorID").cast("int"),
        F.col("tpep_pickup_datetime").cast("timestamp"),
        F.col("tpep_dropoff_datetime").cast("timestamp"),
        F.col("passenger_count").cast("int"),
        F.col("trip_distance").cast("double"),
        F.col("RatecodeID").cast("int"),
        F.col("PULocationID").cast("int"),
        F.col("DOLocationID").cast("int"),
        F.col("payment_type").cast("int"),
        F.col("fare_amount").cast("double"),
        F.col("tip_amount").cast("double"),
        F.col("tolls_amount").cast("double"),
        F.col("total_amount").cast("double")
    )

    df = df.withColumn(
        "source_file",
        F.lit(f.split("/")[-1])
    )

    df = df.withColumn(
        "ingested_at",
        F.current_timestamp()
    )

    mode = "overwrite" if i == 0 else "append"

    df.write.format("delta").mode(mode).saveAsTable(
        "workspace.bronze.yellow_trips"
    )

print("Bronze table created successfully!")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM workspace.bronze.yellow_trips
# MAGIC LIMIT 10;
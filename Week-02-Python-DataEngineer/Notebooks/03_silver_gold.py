# Databricks notebook source
from pyspark.sql import functions as F

bronze = spark.table("workspace.bronze.yellow_trips")

print("Total Bronze records:", bronze.count())

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Read Bronze table
bronze = spark.table("workspace.bronze.yellow_trips")

print("Bronze records:", bronze.count())

# 2. Clean the data
silver = (
    bronze
    .dropDuplicates()
    .filter(F.col("tpep_pickup_datetime").isNotNull())
    .filter(F.col("tpep_dropoff_datetime").isNotNull())
    .filter(F.col("tpep_pickup_datetime") >= "2024-01-01")
    .filter(F.col("tpep_pickup_datetime") < "2024-07-01")
    .filter(F.col("tpep_dropoff_datetime") > F.col("tpep_pickup_datetime"))
    .filter(F.col("trip_distance").between(0.1, 100))
    .filter(F.col("fare_amount") > 0)
    .filter(F.col("total_amount") > 0)
    .filter(F.col("passenger_count").between(1, 6))
)

# 3. Calculate new columns
silver = (
    silver
    .withColumn(
        "trip_duration_minutes",
        (F.unix_timestamp("tpep_dropoff_datetime") -
         F.unix_timestamp("tpep_pickup_datetime")) / 60
    )
    .withColumn(
        "avg_speed",
        F.col("trip_distance") /
        (F.col("trip_duration_minutes") / 60)
    )
    .withColumn(
        "pickup_date",
        F.to_date("tpep_pickup_datetime")
    )
    .withColumn(
        "pickup_hour",
        F.hour("tpep_pickup_datetime")
    )
    .withColumn(
        "pickup_month",
        F.month("tpep_pickup_datetime")
    )
    .withColumn(
        "day_of_week",
        F.date_format("tpep_pickup_datetime", "EEEE")
    )
)

# 4. Save Silver table
silver.write.format("delta").mode("overwrite").saveAsTable(
    "workspace.silver.yellow_trips"
)

# 5. Check results
print("Bronze records:", bronze.count())
print("Silver records:", silver.count())
print("Removed records:", bronze.count() - silver.count())

display(silver.limit(10))

print("Silver Layer Completed Successfully!")

# COMMAND ----------

display(spark.table("workspace.silver.yellow_trips").limit(10))

# COMMAND ----------

# GOLD TABLE 1: DAILY SUMMARY

spark.sql("""
CREATE OR REPLACE TABLE workspace.gold.daily_summary AS
SELECT
    pickup_date,
    COUNT(*) AS trips,
    ROUND(SUM(total_amount), 2) AS revenue,
    ROUND(AVG(trip_distance), 2) AS avg_distance,
    ROUND(AVG(tip_amount), 2) AS avg_tip
FROM workspace.silver.yellow_trips
GROUP BY pickup_date
""")

# GOLD TABLE 2: HOURLY DEMAND

spark.sql("""
CREATE OR REPLACE TABLE workspace.gold.hourly_demand AS
SELECT
    pickup_hour,
    day_of_week,
    COUNT(*) AS trips,
    ROUND(AVG(fare_amount), 2) AS avg_fare
FROM workspace.silver.yellow_trips
GROUP BY pickup_hour, day_of_week
""")

# GOLD TABLE 3: TOP PICKUP ZONES

spark.sql("""
CREATE OR REPLACE TABLE workspace.gold.top_pickup_zones AS
SELECT
    PULocationID,
    COUNT(*) AS trips,
    ROUND(SUM(total_amount), 2) AS revenue
FROM workspace.silver.yellow_trips
GROUP BY PULocationID
""")

print("All three Gold tables created successfully!")

# Display results
display(spark.table("workspace.gold.daily_summary").limit(10))
display(spark.table("workspace.gold.hourly_demand").limit(10))
display(
    spark.table("workspace.gold.top_pickup_zones")
    .orderBy(F.desc("trips"))
    .limit(10)
)

# COMMAND ----------


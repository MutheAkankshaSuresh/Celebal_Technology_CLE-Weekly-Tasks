-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 05 - Incremental load, Delta features, governance
-- MAGIC 1. Upload `orders_batch2.csv` into `/Volumes/celebal_catalog/bronze/landing/orders/`
-- MAGIC 2. Re-run COPY INTO in notebook 02 (only batch2 is loaded), then notebook 03 and 04.

-- COMMAND ----------

SELECT _source_file, COUNT(*) AS rows, MIN(_ingested_at) AS first_load
FROM celebal_catalog.bronze.orders GROUP BY _source_file;

-- COMMAND ----------

-- Delta time travel: audit trail of every change
DESCRIBE HISTORY celebal_catalog.silver.orders;

-- COMMAND ----------

-- Query an older version of the table (change version number as per your history)
SELECT COUNT(*) AS rows_v0 FROM celebal_catalog.silver.orders VERSION AS OF 0;

-- COMMAND ----------

DESCRIBE EXTENDED celebal_catalog.gold.customer_360;

-- COMMAND ----------

-- Table documentation in Unity Catalog
COMMENT ON TABLE celebal_catalog.gold.customer_360 IS 'One row per customer with lifetime value and segment';
COMMENT ON TABLE celebal_catalog.silver.orders_quarantine IS 'Orders that failed data quality checks, with reason';

-- COMMAND ----------

-- Lineage: open Catalog > celebal_catalog > gold > customer_360 > Lineage tab, and screenshot it.
-- Maintenance
OPTIMIZE celebal_catalog.silver.orders;

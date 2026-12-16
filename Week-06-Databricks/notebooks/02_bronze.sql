-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 02 - Bronze layer: raw ingestion
-- MAGIC Rule: keep data AS-IS (all strings) and add audit columns. COPY INTO is idempotent: files already loaded are skipped.

-- COMMAND ----------

CREATE TABLE IF NOT EXISTS celebal_catalog.bronze.customers (
  customer_id STRING, name STRING, email STRING, city STRING, signup_date STRING,
  _source_file STRING, _ingested_at TIMESTAMP);

CREATE TABLE IF NOT EXISTS celebal_catalog.bronze.products (
  product_id STRING, product_name STRING, category STRING, price STRING,
  _source_file STRING, _ingested_at TIMESTAMP);

CREATE TABLE IF NOT EXISTS celebal_catalog.bronze.orders (
  order_id STRING, customer_id STRING, product_id STRING, quantity STRING, discount_pct STRING,
  order_date STRING, payment_method STRING, status STRING,
  _source_file STRING, _ingested_at TIMESTAMP);

-- COMMAND ----------

COPY INTO celebal_catalog.bronze.customers
FROM (SELECT customer_id, name, email, city, signup_date,
             _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
      FROM '/Volumes/celebal_catalog/bronze/landing/customers/')
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true');

-- COMMAND ----------

COPY INTO celebal_catalog.bronze.products
FROM (SELECT product_id, product_name, category, price,
             _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
      FROM '/Volumes/celebal_catalog/bronze/landing/products/')
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true');

-- COMMAND ----------

COPY INTO celebal_catalog.bronze.orders
FROM (SELECT order_id, customer_id, product_id, quantity, discount_pct, order_date, payment_method, status,
             _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
      FROM '/Volumes/celebal_catalog/bronze/landing/orders/')
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true');

-- COMMAND ----------

-- Row counts per source file (run again after uploading batch2 to see incremental load)
SELECT _source_file, COUNT(*) AS rows FROM celebal_catalog.bronze.orders GROUP BY _source_file;

-- COMMAND ----------

SELECT 'customers' AS tbl, COUNT(*) AS rows FROM celebal_catalog.bronze.customers
UNION ALL SELECT 'products', COUNT(*) FROM celebal_catalog.bronze.products
UNION ALL SELECT 'orders',   COUNT(*) FROM celebal_catalog.bronze.orders;

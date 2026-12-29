-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 02 Bronze
-- MAGIC Synthetic data only. Bad rows (duplicates, missing email, negative amount) are added on purpose.

-- COMMAND ----------

USE CATALOG retail_gov;

-- COMMAND ----------

CREATE OR REPLACE TABLE bronze.customers AS
WITH base AS (
  SELECT CAST(id AS INT) AS customer_id,
    concat('Customer ', id) AS full_name,
    CASE WHEN id % 50 = 0 THEN NULL ELSE concat('user', id, '@example.com') END AS email,
    concat('90000', lpad(CAST(id AS STRING), 5, '0')) AS phone,
    concat('ABCDE', lpad(CAST(id AS STRING), 4, '0'), 'F') AS pan_number,
    element_at(array('North','South','East','West'), CAST(id % 4 AS INT) + 1) AS region,
    date_add(DATE'2025-01-01', CAST(id % 365 AS INT)) AS signup_date
  FROM range(1, 201))
SELECT *, current_timestamp() AS ingested_at FROM base
UNION ALL
SELECT *, current_timestamp() FROM base WHERE customer_id <= 5;

-- COMMAND ----------

CREATE OR REPLACE TABLE bronze.orders AS
SELECT CAST(id AS INT) AS order_id,
  CAST(id % 200 AS INT) + 1 AS customer_id,
  element_at(array('Electronics','Grocery','Fashion','Home','Books'), CAST(id % 5 AS INT) + 1) AS category,
  CASE WHEN id % 100 = 0 THEN -1.0 ELSE CAST(100 + (id * 37) % 5000 AS DOUBLE) END AS amount,
  date_add(DATE'2026-01-01', CAST(id % 330 AS INT)) AS order_date,
  current_timestamp() AS ingested_at
FROM range(1, 1001);

-- COMMAND ----------

CREATE OR REPLACE TABLE bronze.employees AS
SELECT CAST(id AS INT) AS employee_id,
  concat('Employee ', id) AS full_name,
  concat('emp', id, '@example.com') AS email,
  element_at(array('Sales','Engineering','Finance','HR'), CAST(id % 4 AS INT) + 1) AS department,
  CAST(400000 + (id * 7919) % 900000 AS INT) AS salary,
  current_timestamp() AS ingested_at
FROM range(1, 41);

-- COMMAND ----------

SELECT 'customers' AS table_name, count(*) AS row_count FROM bronze.customers
UNION ALL SELECT 'orders', count(*) FROM bronze.orders
UNION ALL SELECT 'employees', count(*) FROM bronze.employees;

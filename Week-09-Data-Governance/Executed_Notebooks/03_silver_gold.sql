-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 03 Silver and Gold
-- MAGIC Cleaning and aggregation. These steps also generate the lineage shown in Catalog Explorer.

-- COMMAND ----------

USE CATALOG retail_gov;

-- COMMAND ----------

CREATE OR REPLACE TABLE silver.customers AS
SELECT customer_id, full_name, email, phone, pan_number, region, signup_date
FROM (SELECT *, row_number() OVER (PARTITION BY customer_id ORDER BY ingested_at DESC) AS rn FROM bronze.customers)
WHERE rn = 1 AND email IS NOT NULL;

-- COMMAND ----------

CREATE OR REPLACE TABLE silver.orders AS
SELECT o.order_id, o.customer_id, c.region, o.category, o.amount, o.order_date
FROM bronze.orders o JOIN silver.customers c ON o.customer_id = c.customer_id
WHERE o.amount > 0;

-- COMMAND ----------

ALTER TABLE silver.orders ADD CONSTRAINT positive_amount CHECK (amount > 0);

-- COMMAND ----------

CREATE OR REPLACE TABLE silver.employees AS
SELECT employee_id, full_name, email, department, salary FROM bronze.employees;

-- COMMAND ----------

CREATE OR REPLACE TABLE gold.sales_summary AS
SELECT region, category, date_trunc('MONTH', order_date) AS order_month,
  count(*) AS total_orders, round(sum(amount), 2) AS revenue
FROM silver.orders GROUP BY ALL;

-- COMMAND ----------

CREATE OR REPLACE TABLE gold.customer_360 AS
SELECT c.customer_id, c.full_name, c.email, c.region,
  count(o.order_id) AS total_orders, round(coalesce(sum(o.amount), 0), 2) AS total_spend
FROM silver.customers c LEFT JOIN silver.orders o ON c.customer_id = o.customer_id
GROUP BY ALL;

-- COMMAND ----------

SELECT COUNT(*) AS total_customers
FROM bronze.customers;

-- COMMAND ----------

SELECT COUNT(*) AS total_orders
FROM bronze.orders;

-- COMMAND ----------

SELECT *
FROM bronze.customers
LIMIT 10;

-- COMMAND ----------

SELECT
    customer_id,
    full_name,
    email,
    phone,
    pan_number,
    region,
    signup_date
FROM (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY ingested_at DESC
        ) AS rn
    FROM bronze.customers
)
WHERE rn = 1
AND email IS NOT NULL;

-- COMMAND ----------

SELECT *
FROM silver.orders
LIMIT 10;

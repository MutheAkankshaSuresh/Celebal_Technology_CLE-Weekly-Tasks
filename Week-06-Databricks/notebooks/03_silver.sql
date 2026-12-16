-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 03 - Silver layer: clean, validate, deduplicate, conform
-- MAGIC Bad records are NOT dropped silently: they go to `silver.orders_quarantine` with a reason.

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.silver.products AS
SELECT product_id,
       trim(product_name)        AS product_name,
       trim(category)            AS category,
       try_cast(price AS DOUBLE) AS price
FROM celebal_catalog.bronze.products
WHERE product_id IS NOT NULL AND try_cast(price AS DOUBLE) > 0
QUALIFY ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY _ingested_at DESC) = 1;

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.silver.customers AS
SELECT try_cast(customer_id AS INT)  AS customer_id,
       initcap(trim(name))           AS name,
       CASE WHEN lower(trim(email)) RLIKE r'^[^@\s]+@[^@\s]+\.[^@\s]+$'
            THEN lower(trim(email)) END AS email,           -- invalid email -> NULL
       initcap(trim(city))           AS city,               -- ' PUNE ' -> 'Pune'
       try_to_date(signup_date)      AS signup_date
FROM celebal_catalog.bronze.customers
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY try_cast(customer_id AS INT) ORDER BY _ingested_at DESC) = 1;

-- COMMAND ----------

-- Parse + dedupe + validate orders; every row gets a dq_reason (NULL = good)
CREATE OR REPLACE VIEW celebal_catalog.silver.v_orders_validated AS
WITH parsed AS (
  SELECT try_cast(order_id AS INT)      AS order_id,
         try_cast(customer_id AS INT)   AS customer_id,
         trim(product_id)               AS product_id,
         try_cast(quantity AS INT)      AS quantity,
         coalesce(try_cast(discount_pct AS DOUBLE), 0) AS discount_pct,
         try_to_date(order_date)        AS order_date,
         upper(trim(payment_method))    AS payment_method,
         lower(trim(status))            AS status,
         _source_file, _ingested_at
  FROM celebal_catalog.bronze.orders
),
dedup AS (
  SELECT * FROM parsed
  QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY _ingested_at DESC) = 1
)
SELECT d.*, p.price AS unit_price,
  CASE WHEN d.order_id IS NULL                    THEN 'MISSING_ORDER_ID'
       WHEN d.customer_id IS NULL                 THEN 'MISSING_CUSTOMER'
       WHEN c.customer_id IS NULL                 THEN 'ORPHAN_CUSTOMER'
       WHEN p.product_id IS NULL                  THEN 'UNKNOWN_PRODUCT'
       WHEN d.quantity IS NULL OR d.quantity <= 0 THEN 'INVALID_QUANTITY'
       WHEN d.order_date IS NULL                  THEN 'INVALID_DATE'
  END AS dq_reason
FROM dedup d
LEFT JOIN celebal_catalog.silver.customers c ON d.customer_id = c.customer_id
LEFT JOIN celebal_catalog.silver.products  p ON d.product_id  = p.product_id;

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.silver.orders AS
SELECT order_id, customer_id, product_id, quantity, discount_pct, order_date,
       payment_method, status, unit_price,
       round(quantity * unit_price * (1 - discount_pct / 100), 2) AS revenue,
       _source_file, _ingested_at
FROM celebal_catalog.silver.v_orders_validated
WHERE dq_reason IS NULL;

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.silver.orders_quarantine AS
SELECT order_id, customer_id, product_id, quantity, order_date, dq_reason, _source_file, _ingested_at
FROM celebal_catalog.silver.v_orders_validated
WHERE dq_reason IS NOT NULL;

-- COMMAND ----------

-- Data quality report
SELECT dq_reason, COUNT(*) AS bad_rows
FROM celebal_catalog.silver.orders_quarantine
GROUP BY dq_reason ORDER BY bad_rows DESC;

-- COMMAND ----------

SELECT (SELECT COUNT(*) FROM celebal_catalog.bronze.orders)           AS bronze_rows,
       (SELECT COUNT(*) FROM celebal_catalog.silver.orders)           AS silver_good_rows,
       (SELECT COUNT(*) FROM celebal_catalog.silver.orders_quarantine) AS quarantined_rows;

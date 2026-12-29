-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 04 Metadata
-- MAGIC Comments and tags make data discoverable and classify sensitivity.

-- COMMAND ----------

USE CATALOG retail_gov;

-- COMMAND ----------

COMMENT ON TABLE bronze.customers IS 'Raw customer records with PII';
COMMENT ON TABLE bronze.orders IS 'Raw order transactions';
COMMENT ON TABLE bronze.employees IS 'Raw employee records with salary';
COMMENT ON TABLE silver.customers IS 'One clean row per customer';
COMMENT ON TABLE silver.orders IS 'Valid orders with customer region';
COMMENT ON TABLE silver.employees IS 'Employee master data';
COMMENT ON TABLE gold.sales_summary IS 'Monthly revenue by region and category';
COMMENT ON TABLE gold.customer_360 IS 'Customer profile with lifetime spend';

-- COMMAND ----------

ALTER TABLE bronze.customers SET TAGS ('data_layer'='bronze', 'data_domain'='customer', 'classification'='restricted');
ALTER TABLE bronze.orders SET TAGS ('data_layer'='bronze', 'data_domain'='sales', 'classification'='internal');
ALTER TABLE bronze.employees SET TAGS ('data_layer'='bronze', 'data_domain'='hr', 'classification'='restricted');
ALTER TABLE silver.customers SET TAGS ('data_layer'='silver', 'data_domain'='customer', 'classification'='confidential');
ALTER TABLE silver.orders SET TAGS ('data_layer'='silver', 'data_domain'='sales', 'classification'='internal');
ALTER TABLE silver.employees SET TAGS ('data_layer'='silver', 'data_domain'='hr', 'classification'='restricted');
ALTER TABLE gold.sales_summary SET TAGS ('data_layer'='gold', 'data_domain'='sales', 'classification'='internal');
ALTER TABLE gold.customer_360 SET TAGS ('data_layer'='gold', 'data_domain'='customer', 'classification'='confidential');

-- COMMAND ----------

ALTER TABLE silver.customers ALTER COLUMN email SET TAGS ('pii_type'='email');
ALTER TABLE silver.customers ALTER COLUMN phone SET TAGS ('pii_type'='phone');
ALTER TABLE silver.customers ALTER COLUMN pan_number SET TAGS ('pii_type'='government_id');
ALTER TABLE silver.customers ALTER COLUMN full_name SET TAGS ('pii_type'='name');
ALTER TABLE silver.employees ALTER COLUMN salary SET TAGS ('pii_type'='salary');
ALTER TABLE silver.employees ALTER COLUMN email SET TAGS ('pii_type'='email');
ALTER TABLE gold.customer_360 ALTER COLUMN email SET TAGS ('pii_type'='email');
ALTER TABLE bronze.customers ALTER COLUMN email SET TAGS ('pii_type'='email');
ALTER TABLE bronze.customers ALTER COLUMN phone SET TAGS ('pii_type'='phone');
ALTER TABLE bronze.customers ALTER COLUMN pan_number SET TAGS ('pii_type'='government_id');
ALTER TABLE bronze.employees ALTER COLUMN salary SET TAGS ('pii_type'='salary');

-- COMMAND ----------

ALTER TABLE silver.customers ALTER COLUMN email COMMENT 'Sensitive: email';
ALTER TABLE silver.customers ALTER COLUMN phone COMMENT 'Sensitive: phone';
ALTER TABLE silver.customers ALTER COLUMN pan_number COMMENT 'Sensitive: government_id';
ALTER TABLE silver.customers ALTER COLUMN full_name COMMENT 'Sensitive: name';
ALTER TABLE silver.employees ALTER COLUMN salary COMMENT 'Sensitive: salary';
ALTER TABLE silver.employees ALTER COLUMN email COMMENT 'Sensitive: email';
ALTER TABLE gold.customer_360 ALTER COLUMN email COMMENT 'Sensitive: email';
ALTER TABLE bronze.customers ALTER COLUMN email COMMENT 'Sensitive: email';
ALTER TABLE bronze.customers ALTER COLUMN phone COMMENT 'Sensitive: phone';
ALTER TABLE bronze.customers ALTER COLUMN pan_number COMMENT 'Sensitive: government_id';
ALTER TABLE bronze.employees ALTER COLUMN salary COMMENT 'Sensitive: salary';

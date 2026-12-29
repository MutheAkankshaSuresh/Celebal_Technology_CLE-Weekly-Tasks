-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 01 Setup
-- MAGIC Creates the schemas and **resets** them, so the project can be re-run cleanly.
-- MAGIC 
-- MAGIC Before running: the catalog `retail_gov` must exist (Catalog > + > Create catalog > Standard > Default storage) and you must be in `grp_data_admins`.

-- COMMAND ----------

SHOW CATALOGS LIKE 'retail_gov';

-- COMMAND ----------

USE CATALOG retail_gov;

-- COMMAND ----------

DROP SCHEMA IF EXISTS gold CASCADE;
DROP SCHEMA IF EXISTS silver CASCADE;
DROP SCHEMA IF EXISTS bronze CASCADE;
DROP SCHEMA IF EXISTS governance CASCADE;

-- COMMAND ----------

CREATE SCHEMA bronze COMMENT 'Raw data exactly as received. Contains unmasked PII.';
CREATE SCHEMA silver COMMENT 'Cleaned, deduplicated, validated data.';
CREATE SCHEMA gold COMMENT 'Business-ready tables for reporting.';
CREATE SCHEMA governance COMMENT 'Masking functions, row filters and access mappings.';
COMMENT ON CATALOG retail_gov IS 'Governed retail lakehouse (synthetic data).';

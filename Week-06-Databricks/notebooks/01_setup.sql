-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 01 - Setup: Catalog, Schemas (medallion layers) and Volume
-- MAGIC If CREATE CATALOG is blocked on your workspace, use the default `workspace` catalog and replace `celebal_catalog` everywhere.

-- COMMAND ----------

CREATE CATALOG IF NOT EXISTS celebal_catalog;

-- COMMAND ----------

CREATE SCHEMA IF NOT EXISTS celebal_catalog.bronze COMMENT 'Raw ingested data, as-is';
CREATE SCHEMA IF NOT EXISTS celebal_catalog.silver COMMENT 'Cleaned, validated, conformed data';
CREATE SCHEMA IF NOT EXISTS celebal_catalog.gold   COMMENT 'Business-level aggregates for BI';

-- COMMAND ----------

-- Landing zone for raw files
CREATE VOLUME IF NOT EXISTS celebal_catalog.bronze.landing;

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ### Manual step (UI)
-- MAGIC Catalog > celebal_catalog > bronze > landing > **Create directory** x3: `customers`, `products`, `orders`.
-- MAGIC Upload: `customers.csv` -> customers/, `products.csv` -> products/, `orders_batch1.csv` -> orders/ (ONLY batch1 for now).

-- COMMAND ----------

LIST '/Volumes/celebal_catalog/bronze/landing/customers/';

-- COMMAND ----------

SHOW SCHEMAS IN celebal_catalog;

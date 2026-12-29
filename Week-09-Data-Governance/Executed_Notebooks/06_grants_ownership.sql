-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 06 Access control
-- MAGIC Least privilege: grant to groups, never to individuals.

-- COMMAND ----------

-- Admins: full control
GRANT ALL PRIVILEGES ON CATALOG retail_gov TO `grp_data_admins`;

-- COMMAND ----------

-- Engineers: build and maintain the pipeline
GRANT USE CATALOG ON CATALOG retail_gov TO `grp_data_engineers`;
GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA retail_gov.bronze TO `grp_data_engineers`;
GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA retail_gov.silver TO `grp_data_engineers`;
GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA retail_gov.gold TO `grp_data_engineers`;

-- COMMAND ----------

-- Analysts: gold schema plus two silver tables
GRANT USE CATALOG ON CATALOG retail_gov TO `grp_data_analysts`;
GRANT USE SCHEMA, SELECT ON SCHEMA retail_gov.gold TO `grp_data_analysts`;
GRANT USE SCHEMA ON SCHEMA retail_gov.silver TO `grp_data_analysts`;
GRANT SELECT ON TABLE retail_gov.silver.customers TO `grp_data_analysts`;
GRANT SELECT ON TABLE retail_gov.silver.orders TO `grp_data_analysts`;

-- COMMAND ----------

-- Auditors: can browse metadata, cannot read data
GRANT BROWSE ON CATALOG retail_gov TO `grp_auditors`;

-- COMMAND ----------

-- REVOKE demonstration: a mistaken grant, then its removal
GRANT SELECT ON TABLE retail_gov.silver.employees TO `grp_data_analysts`;
SHOW GRANTS ON TABLE retail_gov.silver.employees;

-- COMMAND ----------

REVOKE SELECT ON TABLE retail_gov.silver.employees FROM `grp_data_analysts`;
SHOW GRANTS ON TABLE retail_gov.silver.employees;

-- COMMAND ----------

-- Ownership belongs to a group, so it survives when a person leaves
ALTER TABLE retail_gov.silver.customers OWNER TO `grp_data_admins`;
ALTER TABLE retail_gov.silver.orders OWNER TO `grp_data_admins`;
ALTER TABLE retail_gov.silver.employees OWNER TO `grp_data_admins`;
ALTER TABLE retail_gov.gold.sales_summary OWNER TO `grp_data_admins`;
ALTER TABLE retail_gov.gold.customer_360 OWNER TO `grp_data_admins`;

-- COMMAND ----------

SHOW GRANTS ON CATALOG retail_gov;

-- COMMAND ----------

SHOW GRANTS ON SCHEMA retail_gov.gold;

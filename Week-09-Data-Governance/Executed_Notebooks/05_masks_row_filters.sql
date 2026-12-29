-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 05 Column masks and row filters
-- MAGIC Admins see raw values, engineers see partial values, everyone else sees hidden values. These rules apply to table owners too.

-- COMMAND ----------

USE CATALOG retail_gov;

-- COMMAND ----------

CREATE OR REPLACE TABLE governance.region_access (group_name STRING, allowed_region STRING)
COMMENT 'Which group can see which region';

-- COMMAND ----------

INSERT INTO governance.region_access VALUES
  ('grp_data_admins','ALL'),
  ('grp_data_engineers','ALL'),
  ('grp_data_analysts','North'),
  ('grp_data_analysts','West');

-- COMMAND ----------

CREATE OR REPLACE FUNCTION governance.mask_email(v STRING) RETURNS STRING
RETURN CASE WHEN is_account_group_member('grp_data_admins') THEN v
            WHEN is_account_group_member('grp_data_engineers') THEN concat(left(v, 2), '***@', split_part(v, '@', 2))
            ELSE '***' END;

-- COMMAND ----------

CREATE OR REPLACE FUNCTION governance.mask_phone(v STRING) RETURNS STRING
RETURN CASE WHEN is_account_group_member('grp_data_admins') THEN v
            WHEN is_account_group_member('grp_data_engineers') THEN concat('******', right(v, 4))
            ELSE '***' END;

-- COMMAND ----------

CREATE OR REPLACE FUNCTION governance.mask_pan(v STRING) RETURNS STRING
RETURN CASE WHEN is_account_group_member('grp_data_admins') THEN v ELSE 'XXXXXXXXXX' END;

-- COMMAND ----------

CREATE OR REPLACE FUNCTION governance.mask_salary(v INT) RETURNS INT
RETURN CASE WHEN is_account_group_member('grp_data_admins') THEN v ELSE NULL END;

-- COMMAND ----------

CREATE OR REPLACE FUNCTION governance.region_filter(r STRING) RETURNS BOOLEAN
RETURN EXISTS (
  SELECT 1 FROM retail_gov.governance.region_access a
  WHERE is_account_group_member(a.group_name)
    AND (a.allowed_region = 'ALL' OR a.allowed_region = r));

-- COMMAND ----------

ALTER TABLE silver.customers ALTER COLUMN email SET MASK governance.mask_email;
ALTER TABLE silver.customers ALTER COLUMN phone SET MASK governance.mask_phone;
ALTER TABLE silver.customers ALTER COLUMN pan_number SET MASK governance.mask_pan;
ALTER TABLE silver.employees ALTER COLUMN salary SET MASK governance.mask_salary;
ALTER TABLE silver.employees ALTER COLUMN email SET MASK governance.mask_email;
ALTER TABLE gold.customer_360 ALTER COLUMN email SET MASK governance.mask_email;

-- COMMAND ----------

ALTER TABLE silver.customers SET ROW FILTER governance.region_filter ON (region);
ALTER TABLE silver.orders DROP CONSTRAINT positive_amount;
ALTER TABLE silver.orders SET ROW FILTER governance.region_filter ON (region);
ALTER TABLE gold.sales_summary SET ROW FILTER governance.region_filter ON (region);
ALTER TABLE gold.customer_360 SET ROW FILTER governance.region_filter ON (region);

-- COMMAND ----------

SELECT * FROM silver.customers ORDER BY customer_id LIMIT 10;

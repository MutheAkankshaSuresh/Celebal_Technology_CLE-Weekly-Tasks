-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 07 Lineage and audit
-- MAGIC The information_schema queries show the current governance state. System tables may not be accessible in every workspace, so those cells report that instead of failing.

-- COMMAND ----------

SELECT table_schema, table_name, table_owner, comment
FROM retail_gov.information_schema.tables
WHERE table_schema IN ('bronze','silver','gold') ORDER BY 1, 2;

-- COMMAND ----------

SELECT * FROM retail_gov.information_schema.table_privileges ORDER BY table_schema, table_name;

-- COMMAND ----------

SELECT * FROM retail_gov.information_schema.column_tags ORDER BY schema_name, table_name;

-- COMMAND ----------

SELECT * FROM retail_gov.information_schema.column_masks;

-- COMMAND ----------

SELECT * FROM retail_gov.information_schema.row_filters;

-- COMMAND ----------

-- MAGIC %python
-- MAGIC def try_show(title, query):
-- MAGIC     print(title)
-- MAGIC     try:
-- MAGIC         display(spark.sql(query))
-- MAGIC     except Exception as e:
-- MAGIC         print("Not available in this workspace:", str(e)[:300])
-- MAGIC 
-- MAGIC try_show("Table lineage", """
-- MAGIC   SELECT source_table_full_name, target_table_full_name, entity_type, created_by, event_time
-- MAGIC   FROM system.access.table_lineage
-- MAGIC   WHERE target_table_catalog = 'retail_gov'
-- MAGIC   ORDER BY event_time DESC LIMIT 50""")
-- MAGIC 
-- MAGIC try_show("Permission changes (audit)", """
-- MAGIC   SELECT event_time, user_identity.email, action_name, request_params
-- MAGIC   FROM system.access.audit
-- MAGIC   WHERE service_name = 'unityCatalog' AND action_name = 'updatePermissions'
-- MAGIC     AND event_date >= current_date() - INTERVAL 7 DAYS
-- MAGIC   ORDER BY event_time DESC LIMIT 50""")

-- COMMAND ----------

DESCRIBE HISTORY retail_gov.silver.customers;

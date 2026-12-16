-- Databricks notebook source
-- MAGIC %md
-- MAGIC # 04 - Gold layer: business-ready aggregates
-- MAGIC Only `completed` orders count as revenue.

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.gold.daily_sales AS
SELECT order_date, COUNT(*) AS orders, SUM(quantity) AS units, round(SUM(revenue),2) AS revenue
FROM celebal_catalog.silver.orders
WHERE status = 'completed'
GROUP BY order_date;

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.gold.monthly_sales_by_category AS
SELECT date_trunc('month', o.order_date) AS month, p.category,
       COUNT(*) AS orders, round(SUM(o.revenue),2) AS revenue
FROM celebal_catalog.silver.orders o
JOIN celebal_catalog.silver.products p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY 1, 2;

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.gold.city_sales AS
SELECT c.city, COUNT(*) AS orders, round(SUM(o.revenue),2) AS revenue
FROM celebal_catalog.silver.orders o
JOIN celebal_catalog.silver.customers c ON o.customer_id = c.customer_id
WHERE o.status = 'completed'
GROUP BY c.city;

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.gold.top_products AS
SELECT p.product_name, p.category, SUM(o.quantity) AS units_sold, round(SUM(o.revenue),2) AS revenue,
       RANK() OVER (ORDER BY SUM(o.revenue) DESC) AS revenue_rank
FROM celebal_catalog.silver.orders o
JOIN celebal_catalog.silver.products p ON o.product_id = p.product_id
WHERE o.status = 'completed'
GROUP BY p.product_name, p.category;

-- COMMAND ----------

CREATE OR REPLACE TABLE celebal_catalog.gold.customer_360 AS
SELECT c.customer_id, c.name, c.city,
       COUNT(o.order_id)                  AS total_orders,
       round(coalesce(SUM(o.revenue),0),2) AS lifetime_value,
       MAX(o.order_date)                  AS last_order_date,
       CASE WHEN coalesce(SUM(o.revenue),0) >= 100000 THEN 'Platinum'
            WHEN coalesce(SUM(o.revenue),0) >= 50000  THEN 'Gold'
            WHEN coalesce(SUM(o.revenue),0) >= 10000  THEN 'Silver'
            ELSE 'Bronze' END             AS segment
FROM celebal_catalog.silver.customers c
LEFT JOIN celebal_catalog.silver.orders o
       ON c.customer_id = o.customer_id AND o.status = 'completed'
GROUP BY c.customer_id, c.name, c.city;

-- COMMAND ----------

-- Return rate by category (cancelled/returned vs all)
CREATE OR REPLACE VIEW celebal_catalog.gold.v_order_status_by_category AS
SELECT p.category, o.status, COUNT(*) AS orders
FROM celebal_catalog.silver.orders o
JOIN celebal_catalog.silver.products p ON o.product_id = p.product_id
GROUP BY p.category, o.status;

-- COMMAND ----------

-- Quick checks (make bar/line charts from these using + > Visualization)
SELECT * FROM celebal_catalog.gold.city_sales ORDER BY revenue DESC;

-- COMMAND ----------

SELECT * FROM celebal_catalog.gold.top_products ORDER BY revenue_rank LIMIT 10;

-- COMMAND ----------

SELECT segment, COUNT(*) AS customers, round(SUM(lifetime_value),2) AS revenue
FROM celebal_catalog.gold.customer_360 GROUP BY segment ORDER BY revenue DESC;

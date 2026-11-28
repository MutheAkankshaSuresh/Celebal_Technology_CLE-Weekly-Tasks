-- =====================================================================
-- Week 1 | Task 1.1.3 | 3 window-function queries (+1 bonus)
--   Q11 RANK        Q12 Running total        Q13 Top-N per group
-- Window functions add a value to EACH ROW without collapsing rows
-- (unlike GROUP BY).  Syntax: func() OVER (PARTITION BY ... ORDER BY ...)
-- =====================================================================
USE celebal_cle_week_sql;

-- ---------------------------------------------------------------------
-- Q11 [RANK] Rank pickup zones by revenue and by trip count
-- RANK()       -> ties share a rank, next rank is skipped (1,2,2,4)
-- DENSE_RANK() -> ties share a rank, no gaps              (1,2,2,3)
-- ---------------------------------------------------------------------
WITH zone_totals AS (
    SELECT z.zone,
           z.borough,
           COUNT(*)                      AS trips,
           ROUND(SUM(t.total_amount), 2) AS revenue
    FROM trips t
    JOIN taxi_zones z ON t.pu_location_id = z.location_id
    WHERE t.total_amount > 0
    GROUP BY z.location_id, z.zone, z.borough
)
SELECT zone,
       borough,
       trips,
       revenue,
       RANK()       OVER (ORDER BY revenue DESC) AS revenue_rank,
       DENSE_RANK() OVER (ORDER BY trips   DESC) AS trips_rank
FROM zone_totals
ORDER BY revenue_rank
LIMIT 15;

-- ---------------------------------------------------------------------
-- Q12 [RUNNING TOTAL] Cumulative daily revenue + rolling 7-day average
-- SUM() OVER (ORDER BY ...) with an explicit frame = running total
-- (dates cover Jan-Mar 2024, the 3 months loaded)
-- ---------------------------------------------------------------------
WITH daily AS (
    SELECT DATE(pickup_datetime)      AS trip_date,
           ROUND(SUM(total_amount),2) AS revenue
    FROM trips
    WHERE total_amount > 0
      AND pickup_datetime >= '2024-01-01'
      AND pickup_datetime <  '2024-04-01'
    GROUP BY DATE(pickup_datetime)
)
SELECT trip_date,
       revenue,
       SUM(revenue) OVER (
           ORDER BY trip_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_revenue,
       ROUND(AVG(revenue) OVER (
           ORDER BY trip_date
           ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
       ), 2) AS rolling_7day_avg
FROM daily
ORDER BY trip_date;

-- ---------------------------------------------------------------------
-- Q13 [TOP-N PER GROUP] Top 3 revenue zones in every borough
-- PARTITION BY borough restarts the numbering for each borough;
-- ROW_NUMBER() gives unique 1,2,3... so WHERE rank_in_borough <= 3 works.
-- (You cannot filter on a window function in the same SELECT -> use a CTE.)
-- ---------------------------------------------------------------------
WITH zone_revenue AS (
    SELECT z.borough,
           z.zone,
           ROUND(SUM(t.total_amount), 2) AS revenue
    FROM trips t
    JOIN taxi_zones z ON t.pu_location_id = z.location_id
    WHERE t.total_amount > 0
    GROUP BY z.location_id, z.borough, z.zone
),
ranked AS (
    SELECT borough,
           zone,
           revenue,
           ROW_NUMBER() OVER (PARTITION BY borough ORDER BY revenue DESC) AS rank_in_borough
    FROM zone_revenue
)
SELECT borough, rank_in_borough, zone, revenue
FROM ranked
WHERE rank_in_borough <= 3
ORDER BY borough, rank_in_borough;

-- ---------------------------------------------------------------------
-- BONUS Q14 [LAG] Day-over-day revenue change
-- LAG(col, 1) reads the previous row's value in the window order.
-- ---------------------------------------------------------------------
WITH daily AS (
    SELECT DATE(pickup_datetime)      AS trip_date,
           ROUND(SUM(total_amount),2) AS revenue
    FROM trips
    WHERE total_amount > 0
      AND pickup_datetime >= '2024-01-01'
      AND pickup_datetime <  '2024-04-01'
    GROUP BY DATE(pickup_datetime)
)
SELECT trip_date,
       revenue,
       LAG(revenue, 1) OVER (ORDER BY trip_date) AS prev_day_revenue,
       ROUND(100 * (revenue - LAG(revenue, 1) OVER (ORDER BY trip_date))
             / LAG(revenue, 1) OVER (ORDER BY trip_date), 2) AS pct_change
FROM daily
ORDER BY trip_date;

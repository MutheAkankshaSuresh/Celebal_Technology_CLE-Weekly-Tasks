-- =====================================================================
-- Week 1 | Task 1.1.2 | 10 queries: filters, joins, GROUP BY, CTEs
-- Dataset: NYC Yellow Taxi trips (January-March 2024, 3 monthly files).
-- Q2 looks at one week in January.
-- =====================================================================
USE celebal_cle_week_sql;

-- ---------------------------------------------------------------------
-- Q1 [FILTER] Long, expensive trips
-- Concepts: WHERE with AND, ORDER BY, LIMIT
-- ---------------------------------------------------------------------
SELECT trip_id, pickup_datetime, trip_distance, fare_amount, total_amount
FROM trips
WHERE trip_distance > 10
  AND fare_amount > 50
ORDER BY fare_amount DESC
LIMIT 20;

-- ---------------------------------------------------------------------
-- Q2 [FILTER] Tipped trips in a one-week window with 2-4 passengers
-- Concepts: date range, IN, comparison. A range filter (>= and <) lets
-- MySQL use the index on pickup_datetime.
-- ---------------------------------------------------------------------
SELECT trip_id, pickup_datetime, passenger_count, fare_amount, tip_amount
FROM trips
WHERE pickup_datetime >= '2024-01-10'
  AND pickup_datetime <  '2024-01-17'
  AND passenger_count IN (2, 3, 4)
  AND tip_amount > 0
ORDER BY tip_amount DESC
LIMIT 50;

-- ---------------------------------------------------------------------
-- Q3 [JOIN + GROUP BY] Trips, average fare and revenue per payment method
-- Concepts: LEFT JOIN to a lookup table, COUNT / AVG / SUM
-- ---------------------------------------------------------------------
SELECT COALESCE(p.description, 'Unmapped') AS payment_method,
       COUNT(*)                            AS trips,
       ROUND(AVG(t.fare_amount), 2)        AS avg_fare,
       ROUND(SUM(t.total_amount), 2)       AS revenue
FROM trips t
LEFT JOIN payment_types p ON t.payment_type = p.payment_type
WHERE t.fare_amount > 0
GROUP BY COALESCE(p.description, 'Unmapped')
ORDER BY trips DESC;

-- ---------------------------------------------------------------------
-- Q4 [JOIN + GROUP BY] Top 10 busiest pickup zones
-- Concepts: INNER JOIN on location id, GROUP BY, ORDER BY ... LIMIT
-- ---------------------------------------------------------------------
SELECT z.zone, z.borough, COUNT(*) AS trips
FROM trips t
JOIN taxi_zones z ON t.pu_location_id = z.location_id
GROUP BY z.location_id, z.zone, z.borough
ORDER BY trips DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Q5 [DOUBLE JOIN] Borough-to-borough trip flows
-- Concepts: joining the SAME lookup table twice with different aliases
-- (DO is a reserved word in MySQL, so we alias them pz / dz)
-- ---------------------------------------------------------------------
SELECT pz.borough                    AS pickup_borough,
       dz.borough                    AS dropoff_borough,
       COUNT(*)                      AS trips,
       ROUND(AVG(t.trip_distance),2) AS avg_distance_miles
FROM trips t
JOIN taxi_zones pz ON t.pu_location_id = pz.location_id
JOIN taxi_zones dz ON t.do_location_id = dz.location_id
GROUP BY pz.borough, dz.borough
ORDER BY trips DESC
LIMIT 15;

-- ---------------------------------------------------------------------
-- Q6 [GROUP BY + HAVING] Demand and tipping by hour of day
-- Concepts: HOUR(); HAVING filters AFTER grouping (WHERE filters BEFORE)
-- ---------------------------------------------------------------------
SELECT HOUR(pickup_datetime)        AS pickup_hour,
       COUNT(*)                     AS trips,
       ROUND(AVG(trip_distance), 2) AS avg_distance,
       ROUND(AVG(tip_amount), 2)    AS avg_tip
FROM trips
WHERE fare_amount > 0
  AND trip_distance > 0
GROUP BY HOUR(pickup_datetime)
HAVING COUNT(*) > 1000
ORDER BY pickup_hour;

-- ---------------------------------------------------------------------
-- Q7 [JOIN + GROUP BY + HAVING] Average tip % by pickup borough
-- Concepts: derived metric inside AVG; credit-card trips only because
-- cash tips are not recorded in this dataset.
-- ---------------------------------------------------------------------
SELECT z.borough,
       COUNT(*)                                          AS trips,
       ROUND(AVG(t.tip_amount / t.fare_amount * 100), 2) AS avg_tip_pct
FROM trips t
JOIN taxi_zones z ON t.pu_location_id = z.location_id
WHERE t.payment_type = 1
  AND t.fare_amount > 0
GROUP BY z.borough
HAVING COUNT(*) >= 100
ORDER BY avg_tip_pct DESC;

-- ---------------------------------------------------------------------
-- Q8 [CTE] Days with above-average revenue
-- Concepts: two chained CTEs; compare each day to the overall daily mean
-- ---------------------------------------------------------------------
WITH daily AS (
    SELECT DATE(pickup_datetime)      AS trip_date,
           COUNT(*)                   AS trips,
           ROUND(SUM(total_amount),2) AS revenue
    FROM trips
    WHERE total_amount > 0
    GROUP BY DATE(pickup_datetime)
),
stats AS (
    SELECT AVG(revenue) AS avg_revenue FROM daily
)
SELECT d.trip_date,
       d.trips,
       d.revenue,
       ROUND(s.avg_revenue, 2) AS avg_daily_revenue
FROM daily d
CROSS JOIN stats s
WHERE d.revenue > s.avg_revenue
ORDER BY d.revenue DESC;

-- ---------------------------------------------------------------------
-- Q9 [CTE + JOIN + CASE] Classify pickup zones by typical trip length
-- Concepts: CTE feeding a join, CASE WHEN for business labels
-- ---------------------------------------------------------------------
WITH zone_stats AS (
    SELECT pu_location_id,
           COUNT(*)           AS trips,
           AVG(fare_amount)   AS avg_fare,
           AVG(trip_distance) AS avg_distance
    FROM trips
    WHERE fare_amount > 0
      AND trip_distance > 0
    GROUP BY pu_location_id
    HAVING COUNT(*) >= 500
)
SELECT z.zone,
       z.borough,
       zs.trips,
       ROUND(zs.avg_fare, 2)     AS avg_fare,
       ROUND(zs.avg_distance, 2) AS avg_distance,
       CASE
           WHEN zs.avg_distance >= 10 THEN 'Long-haul'
           WHEN zs.avg_distance >= 3  THEN 'Medium'
           ELSE 'Short hop'
       END AS trip_profile
FROM zone_stats zs
JOIN taxi_zones z ON zs.pu_location_id = z.location_id
ORDER BY zs.avg_fare DESC
LIMIT 15;

-- ---------------------------------------------------------------------
-- Q10 [CTE + conditional aggregation] Airport pickups as % of trips, by hour
-- Concepts: CTE to select airport zones, LEFT JOIN, SUM(CASE ...)
-- ---------------------------------------------------------------------
WITH airport_zones AS (
    SELECT location_id
    FROM taxi_zones
    WHERE zone LIKE '%Airport%'
),
hourly AS (
    SELECT HOUR(t.pickup_datetime) AS pickup_hour,
           COUNT(*)                AS total_trips,
           SUM(CASE WHEN a.location_id IS NOT NULL THEN 1 ELSE 0 END) AS airport_trips
    FROM trips t
    LEFT JOIN airport_zones a ON t.pu_location_id = a.location_id
    GROUP BY HOUR(t.pickup_datetime)
)
SELECT pickup_hour,
       total_trips,
       airport_trips,
       ROUND(100 * airport_trips / total_trips, 2) AS airport_pct
FROM hourly
ORDER BY pickup_hour;

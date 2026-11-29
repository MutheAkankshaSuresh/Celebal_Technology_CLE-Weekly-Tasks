
-- =====================================================================
-- Week 5 | 07_analytics_queries.sql
-- Business questions answered using the STAR SCHEMA.
-- =====================================================================

USE nyc_taxi_dw;

-- ---------------------------------------------------------------------
-- Q1. Monthly revenue by pickup borough
-- ---------------------------------------------------------------------
SELECT
    d.month_number,
    d.month_name,
    z.borough,
    COUNT(*) AS trips,
    ROUND(SUM(f.total_amount), 2) AS revenue
FROM fact_trips f
JOIN dim_date d
    ON f.pickup_date_key = d.date_key
JOIN dim_zone z
    ON f.pickup_zone_key = z.zone_key
GROUP BY d.month_number, d.month_name, z.borough
ORDER BY d.month_number, revenue DESC;

-- ---------------------------------------------------------------------
-- Q2. Weekday vs weekend behaviour
-- ---------------------------------------------------------------------
SELECT
    CASE WHEN d.is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*) AS trips,
    ROUND(AVG(f.fare_amount), 2) AS avg_fare,
    ROUND(AVG(f.trip_distance), 2) AS avg_distance,
    ROUND(AVG(f.tip_amount), 2) AS avg_tip
FROM fact_trips f
JOIN dim_date d
    ON f.pickup_date_key = d.date_key
GROUP BY d.is_weekend
ORDER BY d.is_weekend;

-- ---------------------------------------------------------------------
-- Q3. Top 10 pickup zones using their CURRENT name
-- ---------------------------------------------------------------------
SELECT
    cz.zone_name,
    cz.borough,
    COUNT(*) AS trips,
    ROUND(SUM(f.total_amount), 2) AS revenue
FROM fact_trips f
JOIN dim_zone hz
    ON f.pickup_zone_key = hz.zone_key
JOIN dim_zone cz
    ON cz.location_id = hz.location_id
   AND cz.is_current = 1
GROUP BY cz.location_id, cz.zone_name, cz.borough
ORDER BY trips DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- Q4. SCD2 proof: trips by Zone 237 version
-- ---------------------------------------------------------------------
SELECT
    z.zone_key,
    z.zone_name,
    z.service_zone,
    z.effective_from,
    z.effective_to,
    COUNT(*) AS trips,
    MIN(d.full_date) AS first_trip_date,
    MAX(d.full_date) AS last_trip_date
FROM fact_trips f
JOIN dim_zone z
    ON f.pickup_zone_key = z.zone_key
JOIN dim_date d
    ON f.pickup_date_key = d.date_key
WHERE z.location_id = 237
GROUP BY
    z.zone_key,
    z.zone_name,
    z.service_zone,
    z.effective_from,
    z.effective_to
ORDER BY z.effective_from;

-- ---------------------------------------------------------------------
-- Q5. Payment mix with percentage of trips
-- ---------------------------------------------------------------------
SELECT
    p.payment_description,
    COUNT(*) AS trips,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_trips,
    ROUND(AVG(f.tip_amount), 2) AS avg_tip
FROM fact_trips f
JOIN dim_payment_type p
    ON f.payment_type_key = p.payment_type_key
GROUP BY p.payment_type_key, p.payment_description
ORDER BY trips DESC;

-- ---------------------------------------------------------------------
-- Q6. Peak pickup hour in each borough
-- ---------------------------------------------------------------------
WITH hourly AS (
    SELECT
        z.borough,
        f.pickup_hour,
        COUNT(*) AS trips
    FROM fact_trips f
    JOIN dim_zone z
        ON f.pickup_zone_key = z.zone_key
    GROUP BY z.borough, f.pickup_hour
),
ranked AS (
    SELECT
        borough,
        pickup_hour,
        trips,
        ROW_NUMBER() OVER (
            PARTITION BY borough
            ORDER BY trips DESC
        ) AS rn
    FROM hourly
)
SELECT
    borough,
    pickup_hour AS peak_hour,
    trips
FROM ranked
WHERE rn = 1
ORDER BY trips DESC;

-- ---------------------------------------------------------------------
-- Q7. Same question using two models
-- (a) Normalized source model
-- ---------------------------------------------------------------------
SELECT
    z.borough,
    DAYNAME(t.pickup_datetime) AS weekday,
    ROUND(SUM(t.total_amount), 2) AS revenue
FROM celebal_cle_week_sql.trips t
JOIN celebal_cle_week_sql.taxi_zones z
    ON t.pu_location_id = z.location_id
WHERE t.pickup_datetime >= '2024-01-01'
  AND t.pickup_datetime < '2025-01-01'
  AND t.dropoff_datetime > t.pickup_datetime
  AND t.trip_distance BETWEEN 0.1 AND 100
  AND t.fare_amount > 0
  AND t.total_amount > 0
  AND t.passenger_count BETWEEN 1 AND 6
GROUP BY z.borough, DAYNAME(t.pickup_datetime)
ORDER BY z.borough, revenue DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- (b) Star schema model
-- ---------------------------------------------------------------------
SELECT
    z.borough,
    d.day_name AS weekday,
    ROUND(SUM(f.total_amount), 2) AS revenue
FROM fact_trips f
JOIN dim_zone z
    ON f.pickup_zone_key = z.zone_key
JOIN dim_date d
    ON f.pickup_date_key = d.date_key
GROUP BY z.borough, d.day_name
ORDER BY z.borough, revenue DESC
LIMIT 10;

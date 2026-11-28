-- =====================================================================
-- Week 1 | 01_data_checks.sql
-- Run these right after loading to confirm the data is there.
-- =====================================================================
USE celebal_cle_week_sql;;

-- 1. Row counts
SELECT 'trips' AS table_name, COUNT(*) AS row_count FROM trips
UNION ALL SELECT 'taxi_zones',    COUNT(*) FROM taxi_zones
UNION ALL SELECT 'payment_types', COUNT(*) FROM payment_types;

-- 2. Date range of the data
SELECT MIN(pickup_datetime) AS first_pickup,
       MAX(pickup_datetime) AS last_pickup
FROM trips;

-- 3. Quick look at 5 rows
SELECT * FROM trips LIMIT 5;

-- 4. Data-quality snapshot (why we filter in later queries)
SELECT
    SUM(fare_amount <= 0)                   AS non_positive_fares,
    SUM(trip_distance = 0)                  AS zero_distance_trips,
    SUM(dropoff_datetime < pickup_datetime) AS dropoff_before_pickup,
    SUM(passenger_count IS NULL)            AS null_passenger_count
FROM trips;

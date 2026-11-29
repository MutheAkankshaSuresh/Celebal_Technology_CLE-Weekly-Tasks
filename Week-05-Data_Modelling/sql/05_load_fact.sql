
-- =====================================================================
-- Week 5 | 05_load_fact.sql
-- Loads fact_trips from the Week 1 source database.
-- Source database: celebal_cle_week_sql
-- =====================================================================

USE nyc_taxi_dw;

-- ---------------------------------------------------------------------
-- Data quality filtering
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_clean_source_trips AS
SELECT *
FROM celebal_cle_week_sql.trips
WHERE pickup_datetime >= '2024-01-01'
  AND pickup_datetime < '2025-01-01'
  AND dropoff_datetime > pickup_datetime
  AND trip_distance BETWEEN 0.1 AND 100
  AND fare_amount > 0
  AND total_amount > 0
  AND passenger_count BETWEEN 1 AND 6;

-- Clear fact table before reload
TRUNCATE TABLE fact_trips;

-- ---------------------------------------------------------------------
-- Load fact table
-- One row = one taxi trip
-- ---------------------------------------------------------------------
INSERT INTO fact_trips
    (pickup_date_key, pickup_zone_key, dropoff_zone_key, payment_type_key,
     pickup_hour, pickup_datetime, dropoff_datetime,
     passenger_count, trip_distance, trip_duration_minutes,
     fare_amount, tip_amount, tolls_amount, total_amount)

SELECT
    d.date_key,
    COALESCE(pz.zone_key, -1),
    COALESCE(dz.zone_key, -1),
    COALESCE(pt.payment_type_key, -1),
    HOUR(t.pickup_datetime),
    t.pickup_datetime,
    t.dropoff_datetime,
    t.passenger_count,
    t.trip_distance,
    ROUND(
        TIMESTAMPDIFF(SECOND, t.pickup_datetime, t.dropoff_datetime) / 60,
        2
    ),
    t.fare_amount,
    COALESCE(t.tip_amount, 0),
    COALESCE(t.tolls_amount, 0),
    t.total_amount

FROM vw_clean_source_trips t

JOIN dim_date d
    ON d.full_date = DATE(t.pickup_datetime)

LEFT JOIN dim_zone pz
    ON pz.location_id = t.pu_location_id
   AND DATE(t.pickup_datetime) >= pz.effective_from
   AND DATE(t.pickup_datetime) < pz.effective_to

LEFT JOIN dim_zone dz
    ON dz.location_id = t.do_location_id
   AND DATE(t.pickup_datetime) >= dz.effective_from
   AND DATE(t.pickup_datetime) < dz.effective_to

LEFT JOIN dim_payment_type pt
    ON pt.payment_type_key = t.payment_type;

-- Row count loaded
SELECT COUNT(*) AS fact_rows_loaded
FROM fact_trips;

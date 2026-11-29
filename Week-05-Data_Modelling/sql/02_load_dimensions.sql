
-- =====================================================================
-- Week 5 | 02_load_dimensions.sql
-- Loads the three dimensions from the Week 1 source database.
-- Run AFTER 01_create_schema.sql.
-- Source database : celebal_cle_week_sql
-- Warehouse      : nyc_taxi_dw
-- =====================================================================

USE nyc_taxi_dw;

-- ---------------------------------------------------------------------
-- dim_date : generate every day of 2024
-- ---------------------------------------------------------------------
INSERT INTO dim_date
    (date_key, full_date, calendar_year, calendar_quarter, month_number,
     month_name, day_of_month, day_of_week, day_name, week_of_year, is_weekend)
WITH RECURSIVE calendar AS (
    SELECT DATE('2024-01-01') AS dt
    UNION ALL
    SELECT dt + INTERVAL 1 DAY
    FROM calendar
    WHERE dt < DATE('2024-12-31')
)
SELECT
    CAST(DATE_FORMAT(dt, '%Y%m%d') AS UNSIGNED),
    dt,
    YEAR(dt),
    QUARTER(dt),
    MONTH(dt),
    MONTHNAME(dt),
    DAY(dt),
    DAYOFWEEK(dt),
    DAYNAME(dt),
    WEEKOFYEAR(dt),
    CASE WHEN DAYOFWEEK(dt) IN (1, 7) THEN 1 ELSE 0 END
FROM calendar;

-- ---------------------------------------------------------------------
-- dim_payment_type : Unknown member + source lookup
-- ---------------------------------------------------------------------
INSERT INTO dim_payment_type (payment_type_key, payment_description)
VALUES (-1, 'Unknown');

INSERT INTO dim_payment_type (payment_type_key, payment_description)
SELECT payment_type, description
FROM celebal_cle_week_sql.payment_types;

-- ---------------------------------------------------------------------
-- dim_zone : initial version of every taxi zone
-- ---------------------------------------------------------------------
INSERT INTO dim_zone
    (zone_key, location_id, borough, zone_name, service_zone,
     effective_from, effective_to, is_current)
VALUES
    (-1, -1, 'Unknown', 'Unknown', 'Unknown',
     '1900-01-01', '9999-12-31', 1);

INSERT INTO dim_zone
    (location_id, borough, zone_name, service_zone,
     effective_from, effective_to, is_current)
SELECT
    location_id,
    COALESCE(borough, 'Unknown'),
    COALESCE(zone, 'Unknown'),
    COALESCE(service_zone, 'Unknown'),
    '1900-01-01',
    '9999-12-31',
    1
FROM celebal_cle_week_sql.taxi_zones;

-- ---------------------------------------------------------------------
-- Quick validation
-- ---------------------------------------------------------------------
SELECT 'dim_date' AS dimension, COUNT(*) AS row_count
FROM dim_date
UNION ALL
SELECT 'dim_payment_type', COUNT(*)
FROM dim_payment_type
UNION ALL
SELECT 'dim_zone', COUNT(*)
FROM dim_zone;

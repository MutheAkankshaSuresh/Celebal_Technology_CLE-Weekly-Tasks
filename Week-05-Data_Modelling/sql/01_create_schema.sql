-- =====================================================================
-- Week 5 | 01_create_schema.sql
-- Builds the STAR SCHEMA in a new database:  nyc_taxi_dw
--
--                 dim_date
--                    |
--   dim_zone ---- fact_trips ---- dim_payment_type
--   (pickup + dropoff roles)
--
--   1 fact table   : fact_trips          (grain = ONE taxi trip)
--   3 dimensions   : dim_date, dim_zone (SCD Type 2), dim_payment_type (SCD Type 1)
--
-- Source (OLTP-style) data comes from the Week 1 database  nyc_taxi.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS nyc_taxi_dw CHARACTER SET utf8mb4;
USE nyc_taxi_dw;

DROP VIEW  IF EXISTS vw_clean_source_trips;
DROP TABLE IF EXISTS fact_trips;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_zone;
DROP TABLE IF EXISTS dim_payment_type;

-- ---------------------------------------------------------------------
-- DIMENSION 1: dim_date  (one row per calendar day)
-- Smart surrogate key in YYYYMMDD form, e.g. 20240115
-- ---------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key         INT         NOT NULL PRIMARY KEY,
    full_date        DATE        NOT NULL,
    calendar_year    SMALLINT    NOT NULL,
    calendar_quarter TINYINT     NOT NULL,
    month_number     TINYINT     NOT NULL,
    month_name       VARCHAR(10) NOT NULL,
    day_of_month     TINYINT     NOT NULL,
    day_of_week      TINYINT     NOT NULL,   -- 1 = Sunday ... 7 = Saturday
    day_name         VARCHAR(10) NOT NULL,
    week_of_year     TINYINT     NOT NULL,
    is_weekend       TINYINT(1)  NOT NULL,
    UNIQUE KEY uq_dim_date_full_date (full_date)
);

-- ---------------------------------------------------------------------
-- DIMENSION 2: dim_zone  (SCD TYPE 2 - keeps full history)
-- zone_key     = surrogate key, one per VERSION of a zone
-- location_id  = business (natural) key from the source system
-- effective_from / effective_to define when a version was valid:
--     valid when  effective_from <= date < effective_to
-- is_current   = 1 only for the latest version of each zone
-- Used TWICE by the fact table (pickup zone and dropoff zone).
-- ---------------------------------------------------------------------
CREATE TABLE dim_zone (
    zone_key       INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
    location_id    SMALLINT     NOT NULL,
    borough        VARCHAR(30)  NOT NULL,
    zone_name      VARCHAR(100) NOT NULL,
    service_zone   VARCHAR(30)  NOT NULL,
    effective_from DATE         NOT NULL,
    effective_to   DATE         NOT NULL DEFAULT '9999-12-31',
    is_current     TINYINT(1)   NOT NULL DEFAULT 1,
    UNIQUE KEY uq_zone_version (location_id, effective_from),
    INDEX idx_zone_current (location_id, is_current)
);

-- ---------------------------------------------------------------------
-- DIMENSION 3: dim_payment_type  (SCD TYPE 1 - overwrite, no history)
-- payment_type_key re-uses the source code (0-6); -1 = Unknown member.
-- ---------------------------------------------------------------------
CREATE TABLE dim_payment_type (
    payment_type_key    SMALLINT    NOT NULL PRIMARY KEY,
    payment_description VARCHAR(40) NOT NULL,
    updated_at          TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP
                                    ON UPDATE CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------------------
-- FACT: fact_trips  (grain = one row per taxi trip)
-- Foreign keys to the dimensions + numeric measures.
-- pickup_hour is a "degenerate dimension" (a simple attribute kept in the fact).
-- ---------------------------------------------------------------------
CREATE TABLE fact_trips (
    trip_key              BIGINT        NOT NULL AUTO_INCREMENT PRIMARY KEY,
    -- dimension keys
    pickup_date_key       INT           NOT NULL,
    pickup_zone_key       INT           NOT NULL,
    dropoff_zone_key      INT           NOT NULL,
    payment_type_key      SMALLINT      NOT NULL,
    -- degenerate attributes
    pickup_hour           TINYINT       NOT NULL,
    pickup_datetime       DATETIME      NOT NULL,
    dropoff_datetime      DATETIME      NOT NULL,
    -- measures
    passenger_count       TINYINT,
    trip_distance         DECIMAL(10,2) NOT NULL,
    trip_duration_minutes DECIMAL(10,2) NOT NULL,
    fare_amount           DECIMAL(10,2) NOT NULL,
    tip_amount            DECIMAL(10,2) NOT NULL,
    tolls_amount          DECIMAL(10,2) NOT NULL,
    total_amount          DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_fact_date    FOREIGN KEY (pickup_date_key)  REFERENCES dim_date (date_key),
    CONSTRAINT fk_fact_pu_zone FOREIGN KEY (pickup_zone_key)  REFERENCES dim_zone (zone_key),
    CONSTRAINT fk_fact_do_zone FOREIGN KEY (dropoff_zone_key) REFERENCES dim_zone (zone_key),
    CONSTRAINT fk_fact_payment FOREIGN KEY (payment_type_key) REFERENCES dim_payment_type (payment_type_key)
);

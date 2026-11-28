
-- =====================================================================
-- Week 1 | 00_schema.sql
-- Celebal CLE Data Engineering | NYC Taxi Project
-- =====================================================================

CREATE DATABASE IF NOT EXISTS celebal_cle_week_sql
CHARACTER SET utf8mb4;

USE celebal_cle_week_sql;

DROP TABLE IF EXISTS trips;
DROP TABLE IF EXISTS taxi_zones;
DROP TABLE IF EXISTS payment_types;

-- Lookup: NYC taxi zones
CREATE TABLE taxi_zones (
    location_id  SMALLINT NOT NULL PRIMARY KEY,
    borough      VARCHAR(30),
    zone         VARCHAR(100),
    service_zone VARCHAR(30)
);

-- Lookup: Payment types
CREATE TABLE payment_types (
    payment_type TINYINT NOT NULL PRIMARY KEY,
    description  VARCHAR(30) NOT NULL
);

INSERT INTO payment_types (payment_type, description) VALUES
    (0, 'Flex fare'),
    (1, 'Credit card'),
    (2, 'Cash'),
    (3, 'No charge'),
    (4, 'Dispute'),
    (5, 'Unknown'),
    (6, 'Voided trip');

-- Fact table: Taxi trips
CREATE TABLE trips (
    trip_id               BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    vendor_id             TINYINT,
    pickup_datetime       DATETIME NOT NULL,
    dropoff_datetime      DATETIME NOT NULL,
    passenger_count       TINYINT,
    trip_distance         DECIMAL(10,2),
    ratecode_id           TINYINT,
    store_and_fwd_flag    CHAR(1),
    pu_location_id        SMALLINT,
    do_location_id        SMALLINT,
    payment_type          TINYINT,
    fare_amount           DECIMAL(10,2),
    extra                 DECIMAL(10,2),
    mta_tax               DECIMAL(10,2),
    tip_amount            DECIMAL(10,2),
    tolls_amount          DECIMAL(10,2),
    improvement_surcharge DECIMAL(10,2),
    total_amount          DECIMAL(10,2),
    congestion_surcharge  DECIMAL(10,2),
    airport_fee           DECIMAL(10,2),
    INDEX idx_pickup_time (pickup_datetime),
    INDEX idx_pu_location (pu_location_id),
    INDEX idx_do_location (do_location_id),
    INDEX idx_payment (payment_type)
);

-- =====================================================================
-- Week 5 | 04_scd_demo.sql
-- Shows SCD TYPE 2 (zone) and SCD TYPE 1 (payment type) in action.
-- The business changes below are SIMULATED for the assignment.
-- Run AFTER 03_scd2_procedure.sql and BEFORE loading the fact table,
-- so that the fact load links every trip to the correct zone version.
-- Run this demo ONCE. To repeat it, start again from 01_create_schema.sql.
-- =====================================================================
USE nyc_taxi_dw;

-- =====================================================================
-- PART A - SCD TYPE 2 on dim_zone  (history is KEPT)
-- Zone 237 = "Upper East Side South"
-- =====================================================================

-- A1. BEFORE: one version only
SELECT zone_key, location_id, borough, zone_name, service_zone,
       effective_from, effective_to, is_current
FROM dim_zone
WHERE location_id = 237;

-- A2. Change 1 (effective 2024-02-01): the zone is renamed
CALL sp_scd2_update_zone(237, 'Manhattan', 'Upper East Side South (Renamed)',
                         'Yellow Zone', '2024-02-01');

-- A3. Change 2 (effective 2024-03-01): the service zone is re-classified
CALL sp_scd2_update_zone(237, 'Manhattan', 'Upper East Side South (Renamed)',
                         'Boro Zone', '2024-03-01');

-- A4. Same values again -> nothing changes (no duplicate version is created)
CALL sp_scd2_update_zone(237, 'Manhattan', 'Upper East Side South (Renamed)',
                         'Boro Zone', '2024-03-15');

-- A5. AFTER: three versions, only the last one is current
--     (surrogate keys such as 512/513 may skip numbers - that is normal and harmless)
SELECT zone_key, location_id, borough, zone_name, service_zone,
       effective_from, effective_to, is_current
FROM dim_zone
WHERE location_id = 237
ORDER BY effective_from;

-- =====================================================================
-- PART B - SCD TYPE 1 on dim_payment_type  (old value is OVERWRITTEN)
-- =====================================================================

-- B1. BEFORE
SELECT payment_type_key, payment_description, updated_at
FROM dim_payment_type
WHERE payment_type_key = 0;

-- B2. Overwrite the label - no new row, no history
-- (SLEEP only makes the updated_at change visible in the demo)
DO SLEEP(2);
UPDATE dim_payment_type
SET payment_description = 'Flex Fare (Dynamic Pricing)'
WHERE payment_type_key = 0;

-- B3. AFTER: same key, new label, the old label is gone for good
SELECT payment_type_key, payment_description, updated_at
FROM dim_payment_type
WHERE payment_type_key = 0;

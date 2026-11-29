-- =====================================================================
-- Week 5 | 06_data_checks.sql
-- Proof that the warehouse is correct. Every check should look "healthy".
-- =====================================================================
USE nyc_taxi_dw;

-- 1. Row reconciliation: fact rows must equal the clean source rows  (diff = 0)
SELECT (SELECT COUNT(*) FROM vw_clean_source_trips) AS expected_rows,
       (SELECT COUNT(*) FROM fact_trips)            AS fact_rows,
       (SELECT COUNT(*) FROM vw_clean_source_trips)
     - (SELECT COUNT(*) FROM fact_trips)            AS difference;

-- 2. Money reconciliation: total revenue must match the source  (diff = 0.00)
SELECT (SELECT ROUND(SUM(total_amount), 2) FROM vw_clean_source_trips) AS source_revenue,
       (SELECT ROUND(SUM(total_amount), 2) FROM fact_trips)            AS fact_revenue;

-- 3. Orphan keys: facts pointing to a missing dimension row  (all must be 0)
SELECT
    SUM(d.date_key         IS NULL) AS orphan_dates,
    SUM(pz.zone_key        IS NULL) AS orphan_pickup_zones,
    SUM(dz.zone_key        IS NULL) AS orphan_dropoff_zones,
    SUM(p.payment_type_key IS NULL) AS orphan_payments
FROM fact_trips f
LEFT JOIN dim_date         d  ON f.pickup_date_key  = d.date_key
LEFT JOIN dim_zone         pz ON f.pickup_zone_key  = pz.zone_key
LEFT JOIN dim_zone         dz ON f.dropoff_zone_key = dz.zone_key
LEFT JOIN dim_payment_type p  ON f.payment_type_key = p.payment_type_key;

-- 4. SCD2 integrity A: zones that do NOT have exactly one current row  (expect 0)
SELECT COUNT(*) AS zones_without_single_current_row
FROM (
    SELECT location_id
    FROM dim_zone
    WHERE is_current = 1
    GROUP BY location_id
    HAVING COUNT(*) <> 1
) AS bad;

-- 5. SCD2 integrity B: pairs of versions with overlapping validity periods  (expect 0)
SELECT COUNT(*) AS overlapping_version_pairs
FROM dim_zone a
JOIN dim_zone b
  ON a.location_id = b.location_id
 AND a.zone_key < b.zone_key
 AND a.effective_from < b.effective_to
 AND b.effective_from < a.effective_to;

-- 6. Unknown-member usage (how many facts fell back to -1)
SELECT SUM(pickup_zone_key  = -1) AS unknown_pickup_zone,
       SUM(dropoff_zone_key = -1) AS unknown_dropoff_zone,
       SUM(payment_type_key = -1) AS unknown_payment
FROM fact_trips;

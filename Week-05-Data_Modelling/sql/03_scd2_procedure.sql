-- =====================================================================
-- Week 5 | 03_scd2_procedure.sql
-- Reusable SCD TYPE 2 logic for dim_zone.
--
--   CALL sp_scd2_update_zone(location_id, borough, zone_name, service_zone, effective_date);
--
-- What it does:
--   1. Finds the CURRENT version of the zone.
--   2. If nothing changed            -> does nothing (no duplicate versions).
--   3. If an attribute changed       -> closes the old row
--                                       (effective_to = effective_date, is_current = 0)
--                                       and inserts a NEW row
--                                       (effective_from = effective_date, is_current = 1).
-- Run with the mysql client (it understands DELIMITER), e.g.
--   mysql -u root -p -e "source sql/03_scd2_procedure.sql"
-- =====================================================================
USE nyc_taxi_dw;

DROP PROCEDURE IF EXISTS sp_scd2_update_zone;

DELIMITER $$

CREATE PROCEDURE sp_scd2_update_zone(
    IN p_location_id    SMALLINT,
    IN p_borough        VARCHAR(30),
    IN p_zone_name      VARCHAR(100),
    IN p_service_zone   VARCHAR(30),
    IN p_effective_date DATE
)
BEGIN
    DECLARE v_key       INT          DEFAULT NULL;
    DECLARE v_borough   VARCHAR(30);
    DECLARE v_zone_name VARCHAR(100);
    DECLARE v_service   VARCHAR(30);
    DECLARE v_from      DATE;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_key = NULL;

    -- 1. read the current version
    SELECT zone_key, borough, zone_name, service_zone, effective_from
      INTO v_key, v_borough, v_zone_name, v_service, v_from
      FROM dim_zone
     WHERE location_id = p_location_id
       AND is_current = 1
     LIMIT 1;

    IF v_key IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'SCD2: zone not found in dim_zone';
    ELSEIF p_effective_date <= v_from THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'SCD2: effective date must be after the current version start';
    ELSEIF NOT (v_borough = p_borough AND v_zone_name = p_zone_name AND v_service = p_service_zone) THEN
        -- 2. something changed: expire the old row and add the new version
        START TRANSACTION;

        UPDATE dim_zone
           SET effective_to = p_effective_date,
               is_current   = 0
         WHERE zone_key = v_key;

        INSERT INTO dim_zone
            (location_id, borough, zone_name, service_zone, effective_from, effective_to, is_current)
        VALUES
            (p_location_id, p_borough, p_zone_name, p_service_zone, p_effective_date, '9999-12-31', 1);

        COMMIT;
    END IF;
END$$

DELIMITER ;

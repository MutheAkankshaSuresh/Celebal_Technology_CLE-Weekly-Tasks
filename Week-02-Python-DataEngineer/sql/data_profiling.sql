SELECT
  COUNT(*) AS total,
  SUM(CASE WHEN passenger_count IS NULL THEN 1 ELSE 0 END) AS null_passengers,
  SUM(CASE WHEN trip_distance <= 0 THEN 1 ELSE 0 END) AS zero_distance,
  SUM(CASE WHEN fare_amount <= 0 THEN 1 ELSE 0 END) AS bad_fare,
  SUM(CASE WHEN tpep_dropoff_datetime <= tpep_pickup_datetime THEN 1 ELSE 0 END) AS bad_time,
  MIN(tpep_pickup_datetime) AS min_pickup,
  MAX(tpep_pickup_datetime) AS max_pickup
FROM nyc_taxi.bronze.yellow_trips;

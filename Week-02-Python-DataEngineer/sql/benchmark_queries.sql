-- Replace <table> with each variant: yellow_trips, trips_partitioned, trips_clustered, trips_zorder
-- Q1
SELECT pickup_month, COUNT(*) FROM nyc_taxi.silver.<table> GROUP BY pickup_month;
-- Q2
SELECT COUNT(*), AVG(fare_amount) FROM nyc_taxi.silver.<table> WHERE pickup_date = '2024-03-15';
-- Q3
SELECT PULocationID, COUNT(*) c FROM nyc_taxi.silver.<table> GROUP BY PULocationID ORDER BY c DESC LIMIT 10;
-- Q4
SELECT pickup_hour, AVG(tip_amount) FROM nyc_taxi.silver.<table> WHERE payment_type = 1 GROUP BY pickup_hour;
-- Q5
SELECT * FROM nyc_taxi.silver.<table> WHERE trip_distance > 30 AND pickup_date BETWEEN '2024-02-01' AND '2024-02-29';

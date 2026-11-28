CREATE OR REPLACE TABLE nyc_taxi.silver.trips_partitioned
PARTITIONED BY (pickup_month) AS SELECT * FROM nyc_taxi.silver.yellow_trips;

CREATE OR REPLACE TABLE nyc_taxi.silver.trips_clustered
CLUSTER BY (pickup_date, PULocationID) AS SELECT * FROM nyc_taxi.silver.yellow_trips;
OPTIMIZE nyc_taxi.silver.trips_clustered;

CREATE OR REPLACE TABLE nyc_taxi.silver.trips_zorder AS SELECT * FROM nyc_taxi.silver.yellow_trips;
OPTIMIZE nyc_taxi.silver.trips_zorder ZORDER BY (pickup_date, PULocationID);

DESCRIBE DETAIL nyc_taxi.silver.yellow_trips;

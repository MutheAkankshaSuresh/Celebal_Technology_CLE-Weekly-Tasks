"""
Week 1 | Task 1.1.1 - Load NYC Yellow Taxi data into MySQL.

Usage (run from the week1-sql folder, after running sql/00_schema.sql):

    python scripts/load_data.py \
        --trips data/yellow_tripdata_2024-01.parquet \
                data/yellow_tripdata_2024-02.parquet \
                data/yellow_tripdata_2024-03.parquet \
        --zones data/taxi_zone_lookup.csv \
        --limit 500000      # max rows PER FILE, 0 = load everything

Connection settings come from environment variables or a .env file
(see ../.env.example). Passwords are never hard-coded.
"""
import argparse
import os
import re
import sys

import pandas as pd
import pyarrow.parquet as pq
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# parquet column (lower-cased) -> MySQL column
TRIP_COLUMN_MAP = {
    "vendorid": "vendor_id",
    "tpep_pickup_datetime": "pickup_datetime",
    "tpep_dropoff_datetime": "dropoff_datetime",
    "passenger_count": "passenger_count",
    "trip_distance": "trip_distance",
    "ratecodeid": "ratecode_id",
    "store_and_fwd_flag": "store_and_fwd_flag",
    "pulocationid": "pu_location_id",
    "dolocationid": "do_location_id",
    "payment_type": "payment_type",
    "fare_amount": "fare_amount",
    "extra": "extra",
    "mta_tax": "mta_tax",
    "tip_amount": "tip_amount",
    "tolls_amount": "tolls_amount",
    "improvement_surcharge": "improvement_surcharge",
    "total_amount": "total_amount",
    "congestion_surcharge": "congestion_surcharge",
    "airport_fee": "airport_fee",
}
ZONE_COLUMN_MAP = {
    "LocationID": "location_id",
    "Borough": "borough",
    "Zone": "zone",
    "service_zone": "service_zone",
}


def get_engine():
    load_dotenv()
    url = URL.create(
        "mysql+pymysql",
        username=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database=os.getenv("MYSQL_DATABASE", "nyc_taxi"),
    )
    return create_engine(url)


def load_zones(engine, path):
    df = pd.read_csv(path).rename(columns=ZONE_COLUMN_MAP)[list(ZONE_COLUMN_MAP.values())]
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM taxi_zones"))
    df.to_sql("taxi_zones", engine, if_exists="append", index=False)
    print(f"Loaded {len(df):,} taxi zones")


def load_trips(engine, path, limit):
    """Append one monthly parquet file to the trips table."""
    # Keep only trips from the month in the file name (e.g. 2024-01) - the raw
    # TLC files contain a few stray rows from other years.
    match = re.search(r"(\d{4}-\d{2})", os.path.basename(path))
    month = match.group(1) if match else None

    print(f"Loading {os.path.basename(path)} ...")
    loaded = 0
    for batch in pq.ParquetFile(path).iter_batches(batch_size=50_000):
        df = batch.to_pandas()
        df.columns = [c.lower() for c in df.columns]
        df = df[[c for c in df.columns if c in TRIP_COLUMN_MAP]].rename(columns=TRIP_COLUMN_MAP)

        if month:
            df = df[df["pickup_datetime"].dt.strftime("%Y-%m") == month]
        if limit:
            df = df.head(limit - loaded)
        if df.empty:
            if limit and loaded >= limit:
                break
            continue

        df.to_sql("trips", engine, if_exists="append", index=False,
                  method="multi", chunksize=5_000)
        loaded += len(df)
        print(f"  ...{loaded:,} trips loaded")
        if limit and loaded >= limit:
            break
    print(f"Finished: {loaded:,} trips in MySQL")


def main():
    parser = argparse.ArgumentParser(description="Load NYC taxi data into MySQL")
    parser.add_argument("--trips", required=True, nargs="+",
                        help="One or more yellow_tripdata_YYYY-MM.parquet files")
    parser.add_argument("--zones", required=True, help="Path to taxi_zone_lookup.csv")
    parser.add_argument("--limit", type=int, default=500_000,
                        help="Max trips to load per file (default 500000, 0 = everything)")
    args = parser.parse_args()

    engine = get_engine()
    load_zones(engine, args.zones)
    with engine.begin() as conn:  # start clean once, then append every month
        conn.execute(text("TRUNCATE TABLE trips"))
    for path in args.trips:
        load_trips(engine, path, args.limit)


if __name__ == "__main__":
    sys.exit(main())

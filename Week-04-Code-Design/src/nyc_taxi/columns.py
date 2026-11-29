"""Column names in one place (DRY): change a name here, not in five files."""

PICKUP = "tpep_pickup_datetime"
DROPOFF = "tpep_dropoff_datetime"
DISTANCE = "trip_distance"
PASSENGERS = "passenger_count"
FARE = "fare_amount"
TIP = "tip_amount"
TOTAL = "total_amount"
PICKUP_ZONE = "PULocationID"

# Columns kept from the raw files (same 13 as the Bronze notebook).
TRIP_COLUMNS: list[str] = [
    "VendorID",
    PICKUP,
    DROPOFF,
    PASSENGERS,
    DISTANCE,
    "RatecodeID",
    PICKUP_ZONE,
    "DOLocationID",
    "payment_type",
    FARE,
    TIP,
    "tolls_amount",
    TOTAL,
]

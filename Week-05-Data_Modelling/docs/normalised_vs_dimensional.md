# Normalised vs Dimensional Model (5 lines)

1. A **normalised (3NF) model** splits data into many small tables so each fact is stored once, which removes duplication and keeps inserts and updates safe for OLTP systems.
2. A **dimensional (star) model** groups data into one central fact table with measures and a few wide dimension tables with descriptive attributes, which is built for reading and analysis in OLAP systems.
3. Answering a business question on a normalised model needs many joins and repeated logic, while on a star schema it is one fact joined to a few dimensions with simple `GROUP BY` queries that run faster.
4. Normalisation saves storage and protects data integrity but is harder for analysts to understand, whereas dimensional modelling deliberately repeats some text (denormalises) to gain speed and readability.
5. In this project the Week 1 tables (`trips`, `taxi_zones`, `payment_types`) are the normalised source, and `fact_trips` with `dim_date`, `dim_zone` (SCD Type 2) and `dim_payment_type` is the star schema built from it.

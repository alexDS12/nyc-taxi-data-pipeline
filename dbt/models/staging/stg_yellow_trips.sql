{{ config(materialized='view') }}

WITH source AS (
    SELECT
        *,
        _TABLE_SUFFIX AS source_year_month
    FROM {{ source('nyc_taxi', 'yellow_trips') }}
)

SELECT
    vendorid AS vendor_id,
    tpep_pickup_datetime AS pickup_at,
    tpep_dropoff_datetime AS dropoff_at,
    passenger_count,
    ratecodeid AS rate_code_id,
    trip_distance,
    store_and_fwd_flag,
    pulocationid AS pickup_location_id,
    dolocationid AS dropoff_location_id,
    payment_type,
    fare_amount,
    extra,
    mta_tax,
    tip_amount,
    tolls_amount,
    improvement_surcharge,
    congestion_surcharge,
    airport_fee,
    cbd_congestion_fee,
    total_amount,
    source_year_month
FROM source
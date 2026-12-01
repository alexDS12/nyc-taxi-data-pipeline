SELECT
    vendor_id,
    pickup_at,
    dropoff_at,
    passenger_count,
    rate_code_id,
    trip_distance,
    pickup_location_id,
    dropoff_location_id,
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
    FORMAT_TIMESTAMP('%Y-%m-%d %H:%M', pickup_at, 'America/New_York') AS pickup_date_et,
    EXTRACT(DAYOFWEEK FROM pickup_at) AS pickup_day_of_week_num,
    FORMAT_DATE('%A', pickup_at) AS day_of_week,
    trip_total_duration_seconds,
    average_speed,
    CASE
        WHEN payment_type = 1 AND fare_amount > 0 AND tip_amount >= 0
        THEN ROUND(tip_amount / fare_amount * 100, 2)
    END AS tip_percentage
FROM {{ ref('int_yellow_trips') }}
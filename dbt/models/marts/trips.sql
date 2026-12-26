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
    trip_total_duration_seconds,
    average_speed,
    CASE
        WHEN payment_type = 1 AND fare_amount > 0 AND tip_amount >= 0
        THEN ROUND(tip_amount / fare_amount * 100, 2)
    END AS tip_percentage,
    source_month_start
FROM {{ ref('int_yellow_trips') }}
WHERE row_issue IS NULL
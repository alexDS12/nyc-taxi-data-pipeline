{{ config(cluster_by='source_year_month') }}

WITH source_trips AS (
    SELECT
        *,
        CASE
            -- Treat trips with same pickup and dropoff but distance and fare as valid ones
            WHEN pickup_at = dropoff_at AND trip_distance > 0 AND fare_amount > 0 THEN NULL
            ELSE TIMESTAMP_DIFF(dropoff_at, pickup_at, SECOND)
        END AS trip_total_duration_seconds,
        PARSE_DATE('%Y%m', source_year_month) AS source_month_start
    FROM {{ ref('stg_yellow_trips') }}
)

SELECT
    *,
    SAFE_DIVIDE(trip_distance, (trip_total_duration_seconds / 3600.0)) AS average_speed,
    CASE
        WHEN NOT (
            pickup_at >= TIMESTAMP(source_month_start)
            AND pickup_at < TIMESTAMP(DATE_ADD(source_month_start, INTERVAL 1 MONTH))
        )
        AND NOT (
            dropoff_at >= TIMESTAMP(source_month_start)
            AND dropoff_at < TIMESTAMP(DATE_ADD(source_month_start, INTERVAL 1 MONTH))
        )
            THEN 'pickup_dropoff_outside_source_month'
        WHEN trip_total_duration_seconds <= 0 THEN 'invalid_trip_duration'
        WHEN trip_distance IS NULL OR trip_distance < 0 THEN 'invalid_distance'
    END AS row_issue
FROM source_trips
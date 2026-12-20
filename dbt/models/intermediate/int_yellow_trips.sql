WITH source_trips AS (
    SELECT
        *,
        TIMESTAMP_DIFF(dropoff_at, pickup_at, SECOND) AS trip_total_duration_seconds
    FROM {{ ref('stg_yellow_trips') }}
),
valid_trips AS (
    SELECT
        *,
        SAFE_DIVIDE(trip_distance, (trip_total_duration_seconds / 3600.0)) AS average_speed
    FROM source_trips
    WHERE trip_total_duration_seconds > 0
)

SELECT *
FROM valid_trips
WHERE average_speed IS NOT NULL
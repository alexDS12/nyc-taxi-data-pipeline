{{ config(materialized='view') }}

SELECT
    trips.*,
    pickup_zones.borough AS pickup_borough,
    pickup_zones.zone AS pickup_zone,
    dropoff_zones.borough AS dropoff_borough,
    dropoff_zones.zone AS dropoff_zone
FROM {{ ref('trips') }} AS trips
LEFT JOIN {{ source('nyc_taxi', 'taxi_zone_lookup') }} AS pickup_zones
    ON trips.pickup_location_id = pickup_zones.location_id
LEFT JOIN {{ source('nyc_taxi', 'taxi_zone_lookup') }} AS dropoff_zones
    ON trips.dropoff_location_id = dropoff_zones.location_id
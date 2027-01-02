SELECT
  DATE(trips.pickup_at) AS pickup_date,
  trips.pickup_location_id,
  zones.zone,
  COUNT(*) AS trip_count,
  SUM(trips.total_amount) AS total_value
FROM {{ ref('trips') }} AS trips
LEFT JOIN {{ source('nyc_taxi', 'taxi_zone_lookup') }} AS zones
  ON trips.pickup_location_id = zones.location_id
GROUP BY pickup_date, trips.pickup_location_id, zones.zone
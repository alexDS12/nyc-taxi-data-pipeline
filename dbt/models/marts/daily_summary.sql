SELECT
  DATE(pickup_at, 'America/New_York') AS pickup_date,
  COUNT(*) AS trip_count,
  SUM(trip_distance) AS total_distance,
  SUM(total_amount) AS total_value
FROM {{ ref('trips') }}
GROUP BY pickup_date
ORDER BY pickup_date
WITH hourly AS (
  SELECT
    DATE(pickup_at) AS pickup_date,
    EXTRACT(HOUR FROM pickup_at) AS pickup_hour,
    COUNT(*) AS trip_count,
    SUM(trip_distance) AS total_distance,
    SUM(fare_amount) AS total_fare,
    SUM(total_amount) AS total_value,
    SUM(trip_total_duration_seconds) AS total_duration_seconds,

    -- Since trips with same pickup and dropoff are valid, calculate average duration from not null rows
    COUNT(trip_total_duration_seconds) AS timed_trip_count
  FROM {{ ref('trips') }}
  -- Only keep dates for files loaded (in months)
  WHERE DATE_TRUNC(DATE(pickup_at), MONTH) IN (
    SELECT DISTINCT source_month_start
    FROM {{ ref('trips') }}
  )
  GROUP BY pickup_date, pickup_hour
)

SELECT
  EXTRACT(DAYOFWEEK FROM pickup_date) AS day_of_week_num,
  FORMAT_DATE('%A', pickup_date) AS day_of_week,
  pickup_hour,
  COUNT(*) AS days_count,
  SUM(trip_count) AS total_trips,
  ROUND(AVG(trip_count), 2) AS avg_trips_per_hour,
  ROUND(SUM(total_distance) / SUM(trip_count), 2) AS avg_distance_per_trip,
  ROUND(AVG(total_value), 2) AS avg_revenue_per_hour,
  ROUND(SUM(total_fare) / SUM(trip_count), 2) AS avg_fare_per_trip,
  ROUND(SAFE_DIVIDE(SUM(total_duration_seconds), SUM(timed_trip_count)), 2) AS avg_duration_seconds_per_trip
FROM hourly
GROUP BY day_of_week_num, day_of_week, pickup_hour
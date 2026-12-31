WITH daily AS (
  SELECT
    DATE(pickup_at) AS pickup_date,
    COUNT(*) AS trip_count,
    SUM(trip_distance) AS total_distance,
    SUM(fare_amount) AS total_fare,
    SUM(total_amount) AS total_value,
    SUM(trip_total_duration_seconds) AS total_duration_seconds,
    SUM(tip_percentage) AS total_tip_percentage,
    COUNT(tip_percentage) AS tip_percentage_count,

    -- Since trips with same pickup and dropoff are valid, calculate average duration from not null rows
    COUNT(trip_total_duration_seconds) AS timed_trip_count
  FROM {{ ref('trips') }}
  -- Only keep dates for files loaded (in months)
  WHERE DATE_TRUNC(DATE(pickup_at), MONTH) IN (
    SELECT DISTINCT source_month_start
    FROM {{ ref('trips') }}
  )
  GROUP BY pickup_date
)

SELECT
  FORMAT_DATE('%A', pickup_date) AS day_of_week,
  COUNT(*) AS days_count,
  SUM(trip_count) AS total_trips,
  ROUND(AVG(trip_count), 2) AS avg_trips_per_day,
  ROUND(SUM(total_distance) / SUM(trip_count), 2) AS avg_distance_per_trip,
  ROUND(AVG(total_value), 2) AS avg_revenue_per_day,
  ROUND(SUM(total_fare) / SUM(trip_count), 2) AS avg_fare_per_trip,
  ROUND(SUM(total_value) / SUM(trip_count), 2) AS avg_total_per_trip,
  ROUND(SUM(total_duration_seconds) / SUM(timed_trip_count), 2) AS avg_duration_seconds_per_trip,
  ROUND(SAFE_DIVIDE(SUM(total_tip_percentage), SUM(tip_percentage_count)), 2) AS avg_tip_percentage_per_trip,
  ROUND(AVG(trip_count) * 100 / SUM(AVG(trip_count)) OVER (), 2) AS pct_weekday_trips
FROM daily
GROUP BY day_of_week
ORDER BY pct_weekday_trips DESC
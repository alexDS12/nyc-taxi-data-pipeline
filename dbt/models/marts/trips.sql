{% set months = var('months', []) %}

{% set partitions_to_replace = [] %}
{% for month in months %}
    {% do partitions_to_replace.append("PARSE_DATE('%Y%m', '" ~ month ~ "')") %}
{% endfor %}

{{
    config(
        materialized='incremental',
        incremental_strategy='insert_overwrite',
        on_schema_change='fail',
        partition_by={
            'field': 'source_month_start',
            'data_type': 'date',
            'granularity': 'month'
        },
        partitions=partitions_to_replace,
        cluster_by='pickup_at'
    )
}}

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

{% if is_incremental() and months | length > 0 %}

AND source_year_month IN ('{{ months | join("', '") }}')

{% endif %}
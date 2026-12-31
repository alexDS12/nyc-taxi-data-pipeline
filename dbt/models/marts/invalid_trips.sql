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
        partitions=partitions_to_replace
    )
}}

SELECT *
FROM {{ ref('int_yellow_trips') }}
WHERE row_issue IS NOT NULL
{% if is_incremental() and months | length > 0 %}

AND source_year_month IN ('{{ months | join("', '") }}')

{% endif %}
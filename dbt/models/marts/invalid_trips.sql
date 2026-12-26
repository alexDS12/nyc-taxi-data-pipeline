SELECT *
FROM {{ ref('int_yellow_trips') }}
WHERE row_issue IS NOT NULL
{{ config(materialized='table') }}

SELECT
    id,
    TRIM(UPPER(name))  AS name,
    LOWER(TRIM(email)) AS email,
    operation,
    loaded_at
FROM {{ ref('bronze_customers') }}
WHERE email IS NOT NULL
  AND name  IS NOT NULL
  AND id    IS NOT NULL
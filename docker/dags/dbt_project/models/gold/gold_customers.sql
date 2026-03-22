{{ config(materialized='table') }}

SELECT
    id,
    name,
    email,
    loaded_at,
    CASE
        WHEN operation = 'c' THEN 'New Customer'
        WHEN operation = 'u' THEN 'Updated Customer'
        WHEN operation = 'd' THEN 'Deleted Customer'
        WHEN operation = 'r' THEN 'Existing Customer'
        ELSE 'Unknown'
    END AS customer_status
FROM {{ ref('silver_customers') }}
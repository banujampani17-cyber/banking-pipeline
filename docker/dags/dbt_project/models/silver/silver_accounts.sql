{{ config(materialized='table') }}

SELECT
    id,
    customer_id,
    UPPER(account_type) AS account_type,
    balance,
    operation,
    loaded_at
FROM {{ ref('bronze_accounts') }}
WHERE id IS NOT NULL
  AND customer_id IS NOT NULL
  AND balance IS NOT NULL
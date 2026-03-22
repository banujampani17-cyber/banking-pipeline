{{ config(materialized='table') }}

SELECT
    id,
    account_id,
    amount,
    UPPER(txn_type) AS txn_type,
    operation,
    loaded_at
FROM {{ ref('bronze_transactions') }}
WHERE id IS NOT NULL
  AND account_id IS NOT NULL
  AND amount IS NOT NULL
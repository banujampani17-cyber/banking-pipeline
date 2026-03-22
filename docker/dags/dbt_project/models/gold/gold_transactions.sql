{{ config(materialized='table') }}

SELECT
    t.id,
    t.account_id,
    t.amount,
    t.txn_type,
    a.account_type,
    a.customer_name,
    CASE
        WHEN t.txn_type = 'CREDIT' THEN 'Money In'
        WHEN t.txn_type = 'DEBIT'  THEN 'Money Out'
        ELSE 'Unknown'
    END AS transaction_label,
    t.operation,
    t.loaded_at
FROM {{ ref('silver_transactions') }} t
LEFT JOIN {{ ref('gold_accounts') }} a
    ON t.account_id = a.id
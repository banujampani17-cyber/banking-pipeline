{{ config(materialized='table') }}

SELECT
    a.id,
    a.customer_id,
    a.account_type,
    a.balance,
    c.name AS customer_name,
    c.email AS customer_email,
    CASE
        WHEN a.balance > 5000 THEN 'Premium'
        WHEN a.balance > 2000 THEN 'Standard'
        ELSE 'Basic'
    END AS account_tier,
    a.operation,
    a.loaded_at
FROM {{ ref('silver_accounts') }} a
LEFT JOIN {{ ref('silver_customers') }} c
    ON a.customer_id = c.id
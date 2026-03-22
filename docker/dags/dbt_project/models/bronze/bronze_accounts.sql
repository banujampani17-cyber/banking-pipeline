{{ config(materialized='view') }}

SELECT
    id,
    customer_id,
    account_type,
    balance,
    operation,
    loaded_at
FROM BANK_DW.BRONZE.RAW_ACCOUNTS
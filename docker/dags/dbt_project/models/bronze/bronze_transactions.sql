{{ config(materialized='view') }}

SELECT
    id,
    account_id,
    amount,
    txn_type,
    operation,
    loaded_at
FROM BANK_DW.BRONZE.RAW_TRANSACTIONS
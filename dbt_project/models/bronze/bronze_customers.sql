{{ config(materialized='view') }}

SELECT
    id,
    name,
    email,
    operation,
    loaded_at
FROM BANK_DW.BRONZE.RAW_CUSTOMERS
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import json
import os

# Secure — reads from environment variables
SNOWFLAKE_ACCOUNT  = os.environ.get('SNOWFLAKE_ACCOUNT',  'AJC80345.us-east-1')
SNOWFLAKE_USER     = os.environ.get('SNOWFLAKE_USER',     'PIPELINE_USER')
SNOWFLAKE_PASSWORD = os.environ.get('SNOWFLAKE_PASSWORD', 'BankingPass123!@#')
MINIO_ACCESS_KEY   = os.environ.get('MINIO_ACCESS_KEY',   'minioadmin')
MINIO_SECRET_KEY   = os.environ.get('MINIO_SECRET_KEY',   'minioadmin')

def extract_from_kafka():
    from kafka import KafkaConsumer
    import json
    import base64

    print("Connecting to Kafka — reading all 3 topics...")

    topics = [
        'bankserver.public.customers',
        'bankserver.public.accounts',
        'bankserver.public.transactions'
    ]

    consumer = KafkaConsumer(
        *topics,
        bootstrap_servers=['kafka:29092'],
        auto_offset_reset='earliest',
        consumer_timeout_ms=8000,
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )

    customers = []
    accounts = []
    transactions = []

    for message in consumer:
        try:
            payload = message.value.get('payload', {})
            after = payload.get('after', {})
            op = payload.get('op', '')
            table = payload.get('source', {}).get('table', '')

            if after:
                if table == 'customers':
                    customers.append({
                        'id': after.get('id'),
                        'name': after.get('name'),
                        'email': after.get('email'),
                        'operation': op
                    })

                elif table == 'accounts':
                    raw_balance = after.get('balance', 0)
                    try:
                        if isinstance(raw_balance, str):
                            decoded = base64.b64decode(raw_balance)
                            balance = int.from_bytes(decoded, byteorder='big') / 100.0
                        else:
                            balance = float(raw_balance)
                    except:
                        balance = 0.0

                    accounts.append({
                        'id': after.get('id'),
                        'customer_id': after.get('customer_id'),
                        'account_type': after.get('account_type'),
                        'balance': balance,
                        'operation': op
                    })

                elif table == 'transactions':
                    raw_amount = after.get('amount', 0)
                    try:
                        if isinstance(raw_amount, str):
                            decoded = base64.b64decode(raw_amount)
                            amount = int.from_bytes(decoded, byteorder='big') / 100.0
                        else:
                            amount = float(raw_amount)
                    except:
                        amount = 0.0

                    transactions.append({
                        'id': after.get('id'),
                        'account_id': after.get('account_id'),
                        'amount': amount,
                        'txn_type': after.get('txn_type'),
                        'operation': op
                    })

        except Exception as e:
            print(f"Error: {e}")
            continue

    consumer.close()
    print(f"✅ Customers: {len(customers)}")
    print(f"✅ Accounts: {len(accounts)}")
    print(f"✅ Transactions: {len(transactions)}")

    return {
        'customers': customers,
        'accounts': accounts,
        'transactions': transactions
    }

def save_to_minio(**context):
    import boto3
    import json
    from datetime import datetime

    data = context['task_instance'].xcom_pull(
        task_ids='extract_from_kafka'
    )

    if not data:
        print("No data found!")
        return None

    print(f"Saving all 3 tables to MinIO...")

    s3_client = boto3.client(
        's3',
        endpoint_url='http://minio:9000',
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY,
        region_name='us-east-1'
    )

    filename = f"banking_data_{datetime.now().strftime('%Y_%m_%d_%H_%M_%S')}.json"

    s3_client.put_object(
        Bucket='banking-data',
        Key=f"all_tables/{filename}",
        Body=json.dumps(data, indent=2)
    )

    print(f"✅ File saved to MinIO: all_tables/{filename}")
    return filename

def load_to_snowflake(**context):
    import snowflake.connector
    import json
    import boto3

    filename = context['task_instance'].xcom_pull(
        task_ids='save_to_minio'
    )

    if not filename:
        print("No file to load!")
        return

    print(f"Reading {filename} from MinIO...")

    s3_client = boto3.client(
        's3',
        endpoint_url='http://minio:9000',
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY,
        region_name='us-east-1'
    )

    response = s3_client.get_object(
        Bucket='banking-data',
        Key=f"all_tables/{filename}"
    )
    data = json.loads(response['Body'].read().decode('utf-8'))

    print(f"Connecting to Snowflake...")
    conn = snowflake.connector.connect(
        user=SNOWFLAKE_USER,
        password=SNOWFLAKE_PASSWORD,
        account=SNOWFLAKE_ACCOUNT,
        warehouse='BANK_WH',
        database='BANK_DW',
        schema='BRONZE'
    )

    cur = conn.cursor()
    cur.execute("USE WAREHOUSE BANK_WH")
    cur.execute("USE DATABASE BANK_DW")
    cur.execute("USE SCHEMA BRONZE")

    # Load CUSTOMERS
    cust_in = 0
    cust_sk = 0
    for r in data.get('customers', []):
        cur.execute("""
            MERGE INTO BRONZE.RAW_CUSTOMERS AS target
            USING (SELECT %s AS id, %s AS name,
                          %s AS email, %s AS operation
            ) AS source ON target.id = source.id
            WHEN NOT MATCHED THEN
                INSERT (id, name, email, operation)
                VALUES (source.id, source.name,
                        source.email, source.operation)
        """, (r.get('id'), r.get('name'),
              r.get('email'), r.get('operation')))
        if cur.rowcount > 0:
            cust_in += 1
        else:
            cust_sk += 1

    # Load ACCOUNTS
    acc_in = 0
    acc_sk = 0
    for r in data.get('accounts', []):
        cur.execute("""
            MERGE INTO BRONZE.RAW_ACCOUNTS AS target
            USING (SELECT %s AS id, %s AS customer_id,
                          %s AS account_type,
                          %s AS balance, %s AS operation
            ) AS source ON target.id = source.id
            WHEN NOT MATCHED THEN
                INSERT (id, customer_id, account_type,
                        balance, operation)
                VALUES (source.id, source.customer_id,
                        source.account_type,
                        source.balance, source.operation)
        """, (r.get('id'), r.get('customer_id'),
              r.get('account_type'), r.get('balance'),
              r.get('operation')))
        if cur.rowcount > 0:
            acc_in += 1
        else:
            acc_sk += 1

    # Load TRANSACTIONS
    txn_in = 0
    txn_sk = 0
    for r in data.get('transactions', []):
        cur.execute("""
            MERGE INTO BRONZE.RAW_TRANSACTIONS AS target
            USING (SELECT %s AS id, %s AS account_id,
                          %s AS amount, %s AS txn_type,
                          %s AS operation
            ) AS source ON target.id = source.id
            WHEN NOT MATCHED THEN
                INSERT (id, account_id, amount,
                        txn_type, operation)
                VALUES (source.id, source.account_id,
                        source.amount, source.txn_type,
                        source.operation)
        """, (r.get('id'), r.get('account_id'),
              r.get('amount'), r.get('txn_type'),
              r.get('operation')))
        if cur.rowcount > 0:
            txn_in += 1
        else:
            txn_sk += 1

    conn.commit()
    cur.close()
    conn.close()

    print(f"✅ Customers: {cust_in} inserted, {cust_sk} skipped")
    print(f"✅ Accounts: {acc_in} inserted, {acc_sk} skipped")
    print(f"✅ Transactions: {txn_in} inserted, {txn_sk} skipped")
    return filename

def run_dbt():
    import subprocess

    print("Running dbt models...")

    result = subprocess.run(
        [
            "/home/airflow/.local/bin/dbt",
            "run",
            "--project-dir", "/opt/airflow/dags/dbt_project",
            "--profiles-dir", "/opt/airflow/dags/dbt_project"
        ],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise Exception("dbt run failed!")

    print("✅ dbt Bronze → Silver → Gold complete!")

with DAG(
    dag_id="banking_pipeline",
    schedule_interval="@daily",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    description="End to end banking data pipeline"
) as dag:

    task1 = PythonOperator(
        task_id="extract_from_kafka",
        python_callable=extract_from_kafka
    )

    task2 = PythonOperator(
        task_id="save_to_minio",
        python_callable=save_to_minio,
        provide_context=True
    )

    task3 = PythonOperator(
        task_id="load_to_snowflake",
        python_callable=load_to_snowflake,
        provide_context=True
    )

    task4 = PythonOperator(
        task_id="run_dbt",
        python_callable=run_dbt
    )

    task1 >> task2 >> task3 >> task4
    
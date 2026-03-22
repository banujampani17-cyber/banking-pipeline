from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import json

def extract_from_kafka():
    from kafka import KafkaConsumer
    import json
    
    print("Connecting to Kafka...")
    consumer = KafkaConsumer(
        'bankserver.public.customers',
        bootstrap_servers=['kafka:29092'],
        auto_offset_reset='earliest',
        consumer_timeout_ms=8000,
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )
    
    records = []
    for message in consumer:
        try:
            payload = message.value.get('payload', {})
            after = payload.get('after', {})
            op = payload.get('op', '')
            if after:
                records.append({
                    'id': after.get('id'),
                    'name': after.get('name'),
                    'email': after.get('email'),
                    'operation': op
                })
        except Exception as e:
            print(f"Error: {e}")
            continue
    
    consumer.close()
    print(f"Extracted {len(records)} records from Kafka!")
    return records

def save_to_minio(**context):
    import boto3
    import json
    from datetime import datetime
    
    records = context['task_instance'].xcom_pull(
        task_ids='extract_from_kafka'
    )
    
    if not records:
        print("No records found!")
        return None
    
    print(f"Saving {len(records)} records to MinIO...")
    
    s3_client = boto3.client(
        's3',
        endpoint_url='http://minio:9000',
        aws_access_key_id='minioadmin',
        aws_secret_access_key='minioadmin',
        region_name='us-east-1'
    )
    
    filename = f"customers_{datetime.now().strftime('%Y_%m_%d_%H_%M_%S')}.json"
    
    s3_client.put_object(
        Bucket='banking-data',
        Key=f"customers/{filename}",
        Body=json.dumps(records, indent=2)
    )
    
    print(f"✅ File saved to MinIO: customers/{filename}")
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
        aws_access_key_id='minioadmin',
        aws_secret_access_key='minioadmin',
        region_name='us-east-1'
    )
    
    response = s3_client.get_object(
        Bucket='banking-data',
        Key=f"customers/{filename}"
    )
    records = json.loads(response['Body'].read().decode('utf-8'))
    
    print(f"Connecting to Snowflake...")
    conn = snowflake.connector.connect(
        user='PIPELINE_USER',
        password='BankingPass123!@#',
        account='AJC80345.us-east-1',
        warehouse='BANK_WH',
        database='BANK_DW',
        schema='BRONZE'
    )
    
    cur = conn.cursor()
    cur.execute("USE WAREHOUSE BANK_WH")
    cur.execute("USE DATABASE BANK_DW")
    cur.execute("USE SCHEMA BRONZE")

    inserted = 0
    skipped = 0
    for record in records:
        cur.execute("""
            MERGE INTO BRONZE.RAW_CUSTOMERS AS target
            USING (
                SELECT %s AS id, %s AS name,
                       %s AS email, %s AS operation
            ) AS source
            ON target.id = source.id
            WHEN NOT MATCHED THEN
                INSERT (id, name, email, operation)
                VALUES (source.id, source.name,
                        source.email, source.operation)
        """, (
            record.get('id'),
            record.get('name'),
            record.get('email'),
            record.get('operation')
        ))

        if cur.rowcount > 0:
            inserted += 1
        else:
            skipped += 1

    conn.commit()
    cur.close()
    conn.close()

    print(f"✅ Inserted {inserted} new records!")
    print(f"⏭️ Skipped {skipped} existing records!")
    return inserted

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
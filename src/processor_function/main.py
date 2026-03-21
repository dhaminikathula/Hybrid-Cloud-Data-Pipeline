import os
import json
import base64
import boto3
from datetime import datetime
import psycopg2
from psycopg2 import sql

def process_event(event, context):
    """Triggered from a message on a Cloud Pub/Sub topic.
    Args:
         event (dict): Event payload.
         context (google.cloud.functions.Context): Metadata for the event.
    """
    pubsub_message = base64.b64decode(event['data']).decode('utf-8')
    data = json.loads(pubsub_message)
    print(f"Received data: {data}")

    record_id = data.get("recordId")
    user_email = data.get("userEmail")
    value = data.get("value")
    
    if not record_id or not user_email or value is None:
        print("Invalid message payload")
        return

    processed_at = datetime.utcnow().isoformat()

    # Write to Cloud SQL
    try:
        db_host = os.environ.get('DB_HOST')
        db_user = os.environ.get('DB_USER')
        db_pass = os.environ.get('DB_PASS')
        db_name = os.environ.get('DB_NAME')

        conn = psycopg2.connect(
            host=db_host,
            database=db_name,
            user=db_user,
            password=db_pass
        )
        cur = conn.cursor()
        
        insert_query = """
            INSERT INTO records (id, user_email, value, processed_at)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """
        cur.execute(insert_query, (record_id, user_email, value, processed_at))
        conn.commit()
        cur.close()
        conn.close()
        print(f"Successfully inserted {record_id} into Cloud SQL.")
        
    except Exception as e:
        print(f"Error inserting to Cloud SQL: {e}")

    # Write to LocalStack DynamoDB
    try:
        aws_access_key_id = os.environ.get("AWS_ACCESS_KEY_ID", "test")
        aws_secret_access_key = os.environ.get("AWS_SECRET_ACCESS_KEY", "test")
        aws_region = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
        dynamodb_endpoint = os.environ.get("DYNAMODB_ENDPOINT_URL")

        dynamodb = boto3.client(
            "dynamodb",
            region_name=aws_region,
            endpoint_url=dynamodb_endpoint,
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key
        )

        dynamodb.put_item(
            TableName="processed-records",
            Item={
                "recordId": {"S": str(record_id)},
                "userEmail": {"S": str(user_email)},
                "value": {"N": str(value)},
                "processedAt": {"S": processed_at}
            }
        )
        print(f"Successfully inserted {record_id} into DynamoDB.")

    except Exception as e:
        print(f"Error inserting to DynamoDB: {e}")

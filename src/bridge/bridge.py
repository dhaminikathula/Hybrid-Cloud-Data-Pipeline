import boto3
import time
import json
import os
from google.cloud import pubsub_v1

print("Bridge app started successfully", flush=True)

AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID", "test")
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY", "test")
AWS_REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")

sqs = boto3.client(
    "sqs",
    region_name=AWS_REGION,
    endpoint_url="http://localstack:4566",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)

# SQS Queue URL format for LocalStack is usually http://<localstack>:4566/000000000000/<queue-name>
QUEUE_URL = "http://localstack:4566/000000000000/data-processing-queue"

# GCP Pub/Sub Setup
PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "your-gcp-project-id")
TOPIC_ID = os.environ.get("PUBSUB_TOPIC", "localstack-events")
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

while True:
    try:
        response = sqs.receive_message(
            QueueUrl=QUEUE_URL,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=5
        )

        messages = response.get("Messages", [])
        if not messages:
            time.sleep(2)
            continue

        for msg in messages:
            print("✅ Message received from SQS:", msg["Body"], flush=True)
            try:
                # If S3 sends a notification, it is wrapped in JSON.
                # If it's a test event we publish directly, or publish the body.
                # Requirements: "The payload of the Pub/Sub message must be the JSON string content of the original S3 file."
                # When S3 sends to SQS, the actual payload is inside `Records[0].s3.object.key` or similar. But wait!
                # Ah, we need to fetch the S3 object if SQS only contains the S3 create event notification.
                # "The payload of the Pub/Sub message must be the JSON string content of the original S3 file."
                
                body_json = json.loads(msg["Body"])
                file_content = ""
                
                # Check if this is an S3 event notification
                if "Records" in body_json and body_json["Records"][0].get("eventSource") == "aws:s3":
                    s3_record = body_json["Records"][0]
                    bucket_name = s3_record["s3"]["bucket"]["name"]
                    object_key = s3_record["s3"]["object"]["key"]
                    
                    # Fetch from S3
                    s3 = boto3.client("s3", endpoint_url="http://localstack:4566", aws_access_key_id=AWS_ACCESS_KEY_ID, aws_secret_access_key=AWS_SECRET_ACCESS_KEY)
                    s3_obj = s3.get_object(Bucket=bucket_name, Key=object_key)
                    file_content = s3_obj["Body"].read()
                else:
                    file_content = msg["Body"].encode("utf-8")

                publisher.publish(topic_path, file_content)
                print("➡️ Message published to Pub/Sub", flush=True)

                sqs.delete_message(
                    QueueUrl=QUEUE_URL,
                    ReceiptHandle=msg["ReceiptHandle"]
                )
                print("🗑️ Message deleted from SQS", flush=True)

            except Exception as e:
                print(f"❌ Error processing or publishing message: {e}", flush=True)
    except Exception as e:
        print(f"❌ Error polling SQS: {e}", flush=True)
        time.sleep(5)


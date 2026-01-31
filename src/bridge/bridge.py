import boto3
import time
import json

print("Bridge app started successfully", flush=True)

sqs = boto3.client(
    "sqs",
    region_name="us-east-1",
    endpoint_url="http://localstack:4566",
    aws_access_key_id="test",
    aws_secret_access_key="test"
)

QUEUE_URL = "http://localstack:4566/000000000000/data-processing-queue"

while True:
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

        sqs.delete_message(
            QueueUrl=QUEUE_URL,
            ReceiptHandle=msg["ReceiptHandle"]
        )

        print("🗑️ Message deleted from SQS", flush=True)

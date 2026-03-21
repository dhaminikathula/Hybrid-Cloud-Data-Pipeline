Hybrid Cloud Data Pipeline
🔹 Project Overview

This project demonstrates a Hybrid Cloud Data Pipeline that simulates AWS services locally using LocalStack, orchestrated via Docker Compose, and provisioned using Terraform.
The system is designed to model real-world cloud data ingestion and event-driven processing patterns.

🏗️ Architecture

Flow:

Events are generated and pushed to Amazon SQS (simulated via LocalStack)

A Python Bridge Application consumes messages from SQS

The architecture is designed to forward events to external systems (e.g., GCP Pub/Sub – conceptual layer)

Infrastructure is provisioned using Terraform (IaC)

🧰 Tech Stack

Docker & Docker Compose – Container orchestration

Terraform – Infrastructure as Code

LocalStack – AWS service emulation

AWS Services – SQS, S3, DynamoDB (simulated)

Python – Bridge application

GitHub – Version control

📁 Project Structure
Hybrid-Cloud-Data-Pipeline/
│
├── docker-compose.yml
├── Dockerfile
├── src/
│   └── bridge/
│       └── bridge.py
├── terraform/
│   ├── providers.tf
│   ├── variables.tf
│   └── localstack.tf
├── notification.json
├── sqs-policy.json
├── test-event.json
└── README.md

🚀 How to Run Locally
1️⃣ Start Services
docker-compose up -d --build

2️⃣ Verify Containers
docker ps

3️⃣ Send Test Message to SQS
aws sqs send-message \
  --queue-url http://localhost:4566/000000000000/data-processing-queue \
  --message-body '{"bucket":"hybrid-cloud-bucket","key":"test-event.json"}' \
  --endpoint-url=http://localhost:4566

🧠 Key Learnings

Hands-on experience with Hybrid Cloud architecture

Practical usage of Infrastructure as Code

Understanding of event-driven systems

Local cloud simulation without real AWS costs

Debugging real-world DevOps issues

🔐 Security Note

All secrets and local runtime artifacts are excluded using .gitignore.
This repository follows GitHub security best practices.

👩‍💻 Author

Dhamini Kathula
Hybrid Cloud & Data Engineering Enthusiast
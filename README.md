   Hybrid Cloud Data Pipeline

Docker · LocalStack · AWS SQS · Python · Terraform

 Project Overview :-

This project demonstrates a Hybrid Cloud Data Pipeline using containerized services and cloud service emulation.
The goal is to simulate event-driven data flow in a hybrid cloud environment by integrating AWS-style services locally and processing messages using a Dockerized Python bridge service.

The pipeline showcases how modern cloud architectures can be designed, deployed, and validated locally before production deployment.

Architecture Overview :-

The system follows a decoupled, event-driven architecture:
Producer → AWS SQS (LocalStack) → Bridge Service (Docker) → Consumer Logic

Key Characteristics:

 -> Loose coupling using message queues
 -> Cloud-agnostic design
 -> Fully containerized execution
 -> Local cloud service emulation

Components Used :-
1️⃣ Docker

Used to containerize the bridge service.
Ensures consistent runtime across systems.
Simplifies deployment and isolation.

2️⃣ LocalStack

Emulates AWS services locally.
Used to simulate AWS SQS.
Enables cloud testing without real AWS credentials.

3️⃣ AWS SQS (via LocalStack)

Acts as the message broker.
Stores and delivers messages asynchronously.
Enables event-driven communication.

4️⃣ Python Bridge Service

Runs inside a Docker container.
Connects to SQS.
Responsible for consuming and processing messages.

5️⃣ Terraform

Used for Infrastructure-as-Code (IaC).
Demonstrates how cloud resources can be provisioned declaratively.
Supports reproducible infrastructure setup.

📂 Project Structure
Hybrid-Cloud-Data-Pipeline/
│── docker-compose.yml
│── Dockerfile
│── README.md
│── .env.example
│── test-event.json
│── sqs-policy.json
│── notification.json
│── submission.json
│
├── src/
│   └── bridge/
│       └── bridge.py
│
└── terraform/
    ├── providers.tf
    ├── variables.tf
    ├── localstack.tf
    ├── terraform.tfstate

⚙️ How the Pipeline Works :-

-> LocalStack runs AWS-like services locally
-> SQS queue is created to accept messages
-> Test messages are published to SQS
-> Bridge service runs inside Docker
-> The bridge connects to SQS and listens for messages
-> Messages are consumed and acknowledged
-> The pipeline validates end-to-end message flow

▶️ Execution Flow
Step 1: Start Services
docker-compose up -d --build

Step 2: Create SQS Queue
aws sqs create-queue \
  --queue-name data-processing-queue \
  --endpoint-url=http://localhost:4566

Step 3: Send Test Message
aws sqs send-message \
  --queue-url http://localhost:4566/000000000000/data-processing-queue \
  --message-body '{"event":"test","source":"hybrid-pipeline"}' \
  --endpoint-url=http://localhost:4566

Step 4: Validate Bridge Execution

The bridge service runs inside Docker and consumes messages from SQS.

✅ Validation & Testing :-

Infrastructure provisioning verified using Terraform.
SQS queue creation and message publishing validated via AWS CLI.
Bridge service execution confirmed inside Docker container.
Message lifecycle (receive → process → delete) successfully demonstrated.

⚠️ Note on Logging :-

Due to stdout buffering behavior in Docker Desktop on Windows, real-time logs may not appear using docker logs.
To validate execution, the bridge service was directly executed inside the running container, confirming correct functionality.

This is a platform-specific behavior, not a pipeline or logic issue.

🎯 Learning Outcomes :-

Through this project, the following concepts were practically implemented:

Hybrid cloud architecture design

Event-driven systems using message queues

Docker containerization

Cloud service emulation using LocalStack

Infrastructure as Code with Terraform

Debugging real-world DevOps issues

🧠 Key Takeaways:-

Cloud pipelines can be fully tested locally

Message queues enable scalable and resilient systems

Docker simplifies service portability

Infrastructure as Code ensures reproducibility

Real-world systems often face platform-specific constraints

🏁 Conclusion

This project successfully demonstrates a hybrid cloud data pipeline using industry-relevant tools and practices.
It highlights how cloud-native architectures can be designed, deployed, and validated in a local development environment, providing a strong foundation for real-world cloud applications.

📎 Future Enhancements

Integrate Google Cloud Pub/Sub

Persist processed records in a database

Add monitoring and logging

Extend pipeline for real-time data ingestion

👨‍💻 Author

Dhamini Sri Raja Jahnavi Kathula
B.Tech – Data Science
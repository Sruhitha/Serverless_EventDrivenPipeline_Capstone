# Serverless Event-Driven Data Pipeline

A scalable, event-driven data pipeline built using AWS serverless services to automate data ingestion, processing, storage, and monitoring without managing infrastructure.

---

## 📖 Project Overview

Modern applications generate massive amounts of data that must be processed efficiently and in real time. Traditional data processing architectures require significant infrastructure management and scaling efforts.

This project presents a **Serverless Event-Driven Data Pipeline** that automatically processes incoming data using AWS serverless technologies. The architecture eliminates server management while providing scalability, fault tolerance, cost efficiency, and high availability.

---

## 🎯 Problem Statement

Organizations need to process continuously generated data with minimal latency while reducing infrastructure costs and operational complexity.

Traditional ETL pipelines often require:
- Manual server provisioning
- Infrastructure maintenance
- Limited scalability
- Higher operational costs

This project addresses these challenges using an event-driven serverless architecture.

---

## 🚀 Objectives

- Build a completely serverless data processing pipeline.
- Automate event-driven data ingestion.
- Process incoming data in real time.
- Store processed data efficiently.
- Monitor system performance and failures.
- Achieve scalability with minimal operational overhead.

---

## 🏗️ System Architecture

```
                Data Source
                     │
                     ▼
              Amazon API Gateway
                     │
                     ▼
              AWS Lambda Function
                     │
          ┌──────────┴──────────┐
          ▼                     ▼
    Amazon DynamoDB         Amazon S3
          │                     │
          └──────────┬──────────┘
                     ▼
              Amazon CloudWatch
```

---

## ☁️ AWS Services Used

| Service | Purpose |
|----------|---------|
| AWS Lambda | Serverless compute for processing events |
| Amazon API Gateway | Receives client requests |
| Amazon S3 | Stores incoming and processed data |
| Amazon DynamoDB | Stores metadata and processed records |
| Amazon CloudWatch | Monitoring, metrics, and logging |
| AWS IAM | Identity and access management |
| AWS CloudFormation / SAM *(Optional)* | Infrastructure as Code |

---

## ⚙️ Features

- Event-driven architecture
- Fully serverless deployment
- Automatic scaling
- Low operational cost
- Real-time data processing
- CloudWatch monitoring
- Secure access using IAM
- Highly available and fault tolerant

---

## 🛠️ Tech Stack

### Cloud
- Amazon Web Services (AWS)

### Programming Language
- Python

### AWS Services
- AWS Lambda
- API Gateway
- Amazon S3
- DynamoDB
- CloudWatch
- IAM

### Version Control
- Git
- GitHub

---

## 📂 Project Structure

```
Serverless_EventDrivenPipeline/
│
├── docs/
│   ├── LiteratureSurvey.pdf
│   ├── ProjectCharter.pdf
│   └── ProblemStatement.pdf
│
├── lambda/
│   ├── ingest_function.py
│   ├── process_function.py
│   └── requirements.txt
│
├── templates/
│   ├── cloudformation.yaml
│   └── sam-template.yaml
│
├── diagrams/
│   └── architecture.png
│
├── README.md
└── LICENSE
```

---

## 🔄 Workflow

1. Client sends data through API Gateway.
2. API Gateway triggers AWS Lambda.
3. Lambda validates and processes the incoming data.
4. Processed data is stored in Amazon S3.
5. Metadata is saved in DynamoDB.
6. CloudWatch monitors logs and execution.
7. Users can retrieve processed data when required.

---

## 📊 Advantages

- No server management
- Auto scaling
- Pay-as-you-go pricing
- High availability
- Fault tolerant
- Faster deployment
- Reduced maintenance

---

## 📚 Literature Survey

The literature survey explores recent advancements in:

- Serverless Computing
- Event-Driven Architecture
- Cloud-native Data Pipelines
- AWS Serverless Technologies
- Scalable Data Processing Systems

The findings helped identify gaps in traditional data pipelines and motivated the adoption of a serverless architecture.

---

## 🔮 Future Enhancements

- Integrate Amazon EventBridge
- Add Amazon SNS notifications
- Use AWS Step Functions for orchestration
- Real-time analytics using Amazon Kinesis
- Dashboard visualization with Amazon QuickSight
- CI/CD using GitHub Actions

---

## 👩‍💻 Team

**Capstone Project**

Department of Computer Science and Engineering

KL University

---

## 📄 License

This project is developed for academic and educational purposes.

---

## ⭐ Repository

If you found this project useful, consider giving it a ⭐ on GitHub.
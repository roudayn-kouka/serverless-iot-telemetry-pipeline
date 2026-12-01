# 🚀 Serverless IoT Telemetry Pipeline on AWS

**An event-driven, serverless architecture for ingesting, processing, and managing IoT telemetry data using AWS managed services.**

The project implements an automated data ingestion pipeline that transforms CSV telemetry files into structured records, processes them asynchronously, and exposes the stored data through a RESTful API.

Built with **AWS SAM, AWS Lambda, Amazon S3, Amazon SQS, Amazon DynamoDB, and Amazon API Gateway**, the solution focuses on scalability, reliability, security, and automated deployment.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Key Features](#-key-features)
- [Telemetry CSV Format](#-telemetry-csv-format)
- [AWS Infrastructure](#-aws-infrastructure)
- [Prerequisites](#-prerequisites)
- [Deployment](#-deployment)
- [REST API Reference](#-rest-api-reference)
- [Local Development & Testing](#-local-development--testing)
- [Reliability & Monitoring](#-reliability--monitoring)
- [Project Structure](#-project-structure)
- [Security Considerations](#-security-considerations)
- [Future Improvements](#-future-improvements)

---

## 🎯 Overview

The Serverless IoT Telemetry Pipeline provides an automated solution for collecting and managing telemetry data from IoT devices.

Instead of processing uploaded files synchronously, the architecture uses an asynchronous, event-driven workflow to separate ingestion from persistence.

**Main workflow:**

1. Upload a CSV telemetry file to Amazon S3.
2. An S3 event automatically triggers an ingestion Lambda function.
3. The function validates and transforms CSV records into structured messages.
4. Validated messages are published to Amazon SQS.
5. A second Lambda function consumes messages and persists them in DynamoDB.
6. API Gateway exposes REST endpoints for managing telemetry records.
7. CloudWatch centralizes application logs and supports operational monitoring.

---

## 🏗️ Architecture

The solution is organized into two independent processing paths:

- **Ingestion pipeline:** S3 → Lambda → SQS.
- **Persistence and API layer:** SQS → Lambda → DynamoDB, with API Gateway providing HTTP access.

### Architecture Diagram

![Serverless IoT Telemetry Pipeline Architecture](docs/architecture.jpg)

### Architecture Flow

```mermaid
flowchart TD
    A["IoT Telemetry CSV"] --> B["Amazon S3"]
    B -->|Object Created| C["Lambda: S3 to SQS"]
    C -->|Validate & Transform| D["Amazon SQS"]
    D --> E["Lambda: SQS to DynamoDB"]
    E --> F[("Amazon DynamoDB")]

    D -.->|Failed Messages| G[("Dead Letter Queue")]

    H["Client / HTTP Request"] --> I["Amazon API Gateway"]
    I --> J["Node.js Lambda"]
    J --> F

    C -.-> K["Amazon CloudWatch"]
    E -.-> K
    J -.-> K
```

### Processing Components

| Component | Responsibility |
|---|---|
| Amazon S3 | Receives and stores telemetry CSV files |
| AWS Lambda | Validates, transforms, and processes telemetry data |
| Amazon SQS | Decouples ingestion and persistence |
| Dead Letter Queue | Captures messages that repeatedly fail processing |
| Amazon DynamoDB | Stores structured telemetry records |
| API Gateway | Exposes HTTP endpoints for CRUD operations |
| CloudWatch | Centralizes logs and supports troubleshooting |

---

## ✨ Key Features

### ☁️ Serverless & Event-Driven Processing

- Event-triggered processing through Amazon S3 notifications.
- Asynchronous message handling with Amazon SQS.
- Independent Lambda functions for ingestion and persistence.
- Automatic scaling through AWS managed services.

### 🔐 Infrastructure as Code & Security

- Complete infrastructure definition using AWS SAM and CloudFormation.
- Server-side encryption for S3 and DynamoDB.
- Least-privilege IAM permissions scoped to project resources.
- S3 public access protection and private storage configuration.

### 🔄 Reliability & Fault Tolerance

- SQS retry mechanisms and Dead Letter Queue integration.
- Partial batch failure handling to retry only unsuccessful records.
- Idempotent persistence operations.
- UTC timestamp normalization.
- DynamoDB point-in-time recovery.

### 🔌 REST API Integration

- RESTful endpoints for Create, Read, Update, and Delete operations.
- Node.js Lambda integration with API Gateway.
- Request validation and structured JSON responses.
- HTTP error handling without exposing internal implementation details.

### 🧪 Automated Testing & CI

- Python unit tests using Pytest.
- JavaScript unit tests using Mocha.
- Mocked AWS services for local testing.
- Dependency management with pip and npm.
- Automated CI checks using GitHub Actions.

---

## 📄 Telemetry CSV Format

The ingestion Lambda expects CSV files containing the following required columns:

```csv
timestamp,location,source,local_dest,local_avg,remote_dest,remote_avg
1735689600,lab,sensor,router,1.2,cloud,2.4
```

**Data validation rules:**

- `timestamp`: Unix timestamp in seconds.
- `location`: Telemetry location.
- `source`: Originating sensor or device.
- `local_dest`: Local destination.
- `local_avg`: Numeric local average value.
- `remote_dest`: Remote destination.
- `remote_avg`: Numeric remote average value.

Additional CSV columns are ignored.

The ingestion function converts Unix timestamps into UTC `date` and `time` attributes, which are used as the composite primary key in DynamoDB.

---

## ⚙️ AWS Infrastructure

The complete infrastructure is defined in `template.yaml` and deployed through AWS SAM.

| AWS Resource | Configuration |
|---|---|
| Amazon S3 | Private bucket with server-side encryption |
| Amazon SQS | Main processing queue |
| SQS DLQ | 14-day message retention, maximum 5 receives before redrive |
| Amazon DynamoDB | Encrypted, on-demand billing, composite primary key |
| DynamoDB Recovery | Point-in-time recovery enabled |
| AWS Lambda | Python ingestion and persistence functions, Node.js API function |
| API Gateway | REST API integration |
| IAM | Resource-scoped execution permissions |
| CloudWatch | Lambda execution logs |

---

## 📋 Prerequisites

Ensure the following tools are installed and configured:

| Tool | Purpose |
|---|---|
| AWS CLI | AWS account authentication and resource management |
| AWS SAM CLI | Serverless application build and deployment |
| Python 3.12 | Ingestion and persistence Lambda functions |
| Node.js 20 | API Lambda function and JavaScript tests |
| npm | Node.js dependency management |
| Git | Source code management |

Configure your AWS credentials before deployment:

```bash
aws configure
aws sts get-caller-identity
```

---

## 🚀 Deployment

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd <REPOSITORY_NAME>
```

### 2. Validate the SAM template

```bash
sam validate --template-file template.yaml
```

### 3. Build the application

```bash
sam build --template-file template.yaml
```

### 4. Deploy the infrastructure

```bash
sam deploy --guided
```

The guided deployment generates a `samconfig.toml` file containing environment-specific deployment settings.

**Important:** Never commit AWS credentials, access keys, or sensitive configuration values.

### 5. Retrieve deployment outputs

```bash
aws cloudformation describe-stacks \
  --stack-name <stack-name> \
  --query "Stacks[0].Outputs"
```

The deployment provides important outputs, including:

- `DataBucketName`: S3 bucket used for telemetry uploads.
- `ApiUrl`: Base URL of the deployed REST API.

### 6. Upload a telemetry CSV file

```bash
aws s3 cp telemetry.csv s3://<bucket-name>/telemetry.csv
```

Uploading the file automatically triggers the ingestion pipeline.

---

## 🔌 REST API Reference

The API Gateway endpoint provides CRUD operations for telemetry records.

### Available Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/messages` | Retrieve all messages |
| GET | `/messages/{date}?time=HH:MM:SS` | Retrieve a specific message |
| POST | `/messages` | Create a telemetry message |
| PUT | `/messages/{date}?time=HH:MM:SS` | Update an existing message |
| DELETE | `/messages/{date}?time=HH:MM:SS` | Delete a message |

### Example Requests

Set the deployed API URL:

```bash
export API_URL="<YOUR_API_URL>"
```

**1. Retrieve all messages**

```bash
curl "$API_URL/messages"
```

**2. Retrieve a specific message**

```bash
curl "$API_URL/messages/2025-01-01?time=00:00:00"
```

**3. Create a telemetry message**

```bash
curl -X POST "$API_URL/messages" \
  -H "Content-Type: application/json" \
  -d '{
    "Item": {
      "date": "2025-01-01",
      "time": "00:00:00",
      "location": "lab",
      "source": "sensor",
      "local_dest": "router",
      "local_avg": 1.2,
      "remote_dest": "cloud",
      "remote_avg": 2.4
    }
  }'
```

**4. Update a telemetry message**

```bash
curl -X PUT "$API_URL/messages/2025-01-01?time=00:00:00" \
  -H "Content-Type: application/json" \
  -d '{
    "UpdateExpression": "SET #avg = :avg",
    "ExpressionAttributeNames": {
      "#avg": "local_avg"
    },
    "ExpressionAttributeValues": {
      ":avg": 1.5
    }
  }'
```

**5. Delete a telemetry message**

```bash
curl -X DELETE "$API_URL/messages/2025-01-01?time=00:00:00"
```

### API Behavior

- JSON request and response format.
- Required field validation.
- Structured HTTP error responses.
- `409 Conflict` when creating a record with an existing composite key.
- Internal error details are not exposed to API clients.

---

## 🧪 Local Development & Testing

The project includes automated tests for Python and Node.js Lambda functions.

### Node.js Tests

Install dependencies:

```bash
cd lambda_apigtw_to_dynamodb
npm ci
```

Run the test suite:

```bash
npm test
```

### Python Tests

From the repository root:

```bash
python -m pip install \
  -r lambda_s3_to_sqs/requirements.txt \
  -r lambda_sqs_to_dynamodb/requirements.txt \
  pytest moto
```

Run the tests:

```bash
python -m pytest
```

**Testing strategy:**

- Mock AWS service interactions.
- Validate CSV processing and data transformations.
- Test message handling and error scenarios.
- Verify API request validation and CRUD operations.

The unit test suite does not require production AWS resources.

---

## 📊 Reliability & Monitoring

Reliability is addressed at multiple stages of the processing pipeline.

| Mechanism | Benefit |
|---|---|
| SQS retries | Handles transient processing failures |
| Partial batch responses | Retries only failed messages |
| Dead Letter Queue | Isolates repeatedly failing messages |
| Idempotent writes | Prevents duplicate persistence |
| DynamoDB PITR | Supports point-in-time data recovery |
| CloudWatch Logs | Supports debugging and operational visibility |
| UTC normalization | Ensures consistent timestamp representation |

### Production Recommendations

For a production environment, consider extending the solution with:

- API authentication using Amazon Cognito or JWT.
- API throttling and request rate limiting.
- CloudWatch alarms for Lambda errors and DLQ message depth.
- S3 lifecycle policies for uploaded CSV files.
- Enhanced monitoring dashboards and operational alerts.

---

## 📁 Project Structure

```text
serverless-iot-telemetry/
│
├── docs/
│   └── architecture.jpg
│
├── lambda_s3_to_sqs/
│   ├── app.py
│   └── requirements.txt
│
├── lambda_sqs_to_dynamodb/
│   ├── app.py
│   └── requirements.txt
│
├── lambda_apigtw_to_dynamodb/
│   ├── app.js
│   ├── package.json
│   └── package-lock.json
│
├── template.yaml
├── samconfig.toml
├── .gitignore
└── README.md
```

---

## 🔐 Security Considerations

Security is integrated into the infrastructure and application design:

- Least-privilege IAM execution roles.
- Server-side encryption for stored data.
- Private S3 bucket configuration.
- Resource-scoped access permissions.
- Input validation and controlled API error responses.
- No AWS credentials embedded in application source code.

**Note:** API authentication and throttling are identified as production enhancements and are not currently implemented.

---

## 🛣️ Future Improvements

Potential extensions to the architecture include:

- API authentication and authorization.
- CloudWatch dashboards and automated alerting.
- Infrastructure deployment across multiple environments.
- Extended integration and end-to-end testing.
- Automated deployment workflows with separate development and production stages.

---

## 🛠️ Technology Stack

**Cloud & Serverless:** AWS Lambda, Amazon S3, Amazon SQS, Amazon DynamoDB, Amazon API Gateway, AWS SAM, CloudFormation.

**Infrastructure & Security:** IAM, AWS KMS, CloudWatch, S3 encryption, least-privilege access.

**Development:** Python 3.12, Node.js 20, REST APIs.

**Testing & CI:** Pytest, Mocha, Moto, GitHub Actions.

---

## 👩‍💻 Author

**Roudayna Kouka**

Software Engineering Student | Cloud, DevOps & DevSecOps Enthusiast

- GitHub: https://github.com/roudayn-kouka
- LinkedIn: Add your LinkedIn profile URL

---

⭐ If you find this project interesting, feel free to explore the repository and share your feedback!
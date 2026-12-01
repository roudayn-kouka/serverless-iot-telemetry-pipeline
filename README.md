# Serverless IoT Telemetry Pipeline

An event-driven AWS pipeline for ingesting IoT telemetry from CSV files, processing
it asynchronously, and exposing the stored data through an HTTP API.

## Architecture

```text
CSV uploaded to S3
        |
        v
Lambda: S3 -> SQS  --->  SQS ---> Lambda: SQS -> DynamoDB
                                             |
API Gateway ---> Lambda: API ----------------+
```

The stack is defined in [`template.yaml`](./template.yaml) and creates:

- an encrypted, private S3 bucket for CSV uploads;
- an SQS queue with a 14-day dead-letter queue and five delivery attempts;
- a DynamoDB table using `date` and `time` as its composite key;
- Python Lambda functions for ingestion and persistence;
- a Node.js Lambda function behind API Gateway.

All IAM policies are scoped to the resources created by the stack.

## Prerequisites

- AWS CLI configured with credentials;
- AWS SAM CLI;
- Python 3.12;
- Node.js 20 and npm.

## Deploy

```bash
sam validate --template-file template.yaml
sam build --template-file template.yaml
sam deploy --guided
```

The guided deployment creates a `samconfig.toml` containing environment-specific
settings. Do not commit credentials or secrets.

After deployment, retrieve outputs:

```bash
aws cloudformation describe-stacks \
  --stack-name <stack-name> \
  --query "Stacks[0].Outputs"
```

Upload a CSV file to the bucket returned by `DataBucketName`:

```bash
aws s3 cp telemetry.csv s3://<bucket-name>/telemetry.csv
```

The CSV header must contain:

```text
timestamp,location,source,local_dest,local_avg,remote_dest,remote_avg
```

Timestamps are Unix seconds and are converted to UTC.

## API

The `ApiUrl` stack output is the base URL.

| Method | Path | Query | Description |
|---|---|---|---|
| GET | `/messages` | - | List messages (DynamoDB scan) |
| GET | `/messages/{date}` | `time=HH:MM:SS` | Read one message |
| POST | `/messages` | - | Create a message |
| PUT | `/messages/{date}` | `time=HH:MM:SS` | Update a message |
| DELETE | `/messages/{date}` | `time=HH:MM:SS` | Delete a message |

Example create request:

```bash
curl -X POST "$API_URL/messages" \
  -H "Content-Type: application/json" \
  -d '{"Item":{"date":"2024-01-01","time":"12:00:00","location":"lab","source":"sensor","local_dest":"router","local_avg":1.2,"remote_dest":"cloud","remote_avg":2.4}}'
```

The API validates required keys, avoids exposing stack traces, and returns `409`
when a create request would overwrite an existing item.

## Local development and tests

Install the JavaScript dependencies:

```bash
cd lambda_apigtw_to_dynamodb
npm ci
npm test
```

Install Python dependencies and run tests from the repository root:

```bash
python -m pip install -r lambda_s3_to_sqs/requirements.txt \
  -r lambda_sqs_to_dynamodb/requirements.txt \
  pytest moto
python -m pytest
```

Tests should mock AWS clients; no production AWS resources are required for the
unit test suite.

## Reliability and operations

- SQS partial batch responses retry only failed messages.
- Poison messages eventually go to `TelemetryDlq`.
- DynamoDB writes are performed through the SQS consumer, isolating ingestion
  from transient database failures.
- CloudWatch logs use the `LOG_LEVEL` environment variable.
- For production, add API authentication (for example JWT/Cognito), API
  throttling, alarms for Lambda errors and DLQ depth, and a retention policy for
  uploaded files.

## Project layout

```text
template.yaml
lambda_s3_to_sqs/          # S3 event -> validated CSV -> SQS
lambda_sqs_to_dynamodb/    # SQS commands -> DynamoDB
lambda_apigtw_to_dynamodb/ # API Gateway CRUD handlers
```

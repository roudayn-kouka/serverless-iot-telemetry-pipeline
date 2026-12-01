import csv
import datetime
import io
import json
import logging
import os
import urllib.parse

import boto3

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))

sqs_client = boto3.client("sqs")
s3_client = boto3.client("s3")
SQS_QUEUE_URL = os.environ.get("SQS_QUEUE_URL")
TABLE_NAME = os.environ.get("TABLE_NAME")


def lambda_handler(event, context):
    """Convert every CSV object notification into SQS messages."""
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"], encoding="utf-8")
        for message in read_csv_file(bucket, key):
            send_sqs_message(json.dumps(message, separators=(",", ":")))
    return {"processed": len(event.get("Records", []))}


def read_csv_file(bucket, key):
    response = s3_client.get_object(Bucket=bucket, Key=key)
    content = response["Body"].read().decode("utf-8-sig")
    rows = csv.DictReader(io.StringIO(content))
    required = {"timestamp", "location", "source", "local_dest", "local_avg",
                "remote_dest", "remote_avg"}
    if not rows.fieldnames or not required.issubset(rows.fieldnames):
        raise ValueError("CSV header does not contain the required telemetry columns")
    return [convert_message(row) for row in rows]


def convert_message(row):
    timestamp = datetime.datetime.fromtimestamp(float(row["timestamp"]), datetime.timezone.utc)
    return {
        "TableName": TABLE_NAME,
        "Item": {
            "date": {"S": timestamp.date().isoformat()},
            "time": {"S": timestamp.strftime("%H:%M:%S")},
            "location": {"S": row["location"]},
            "source": {"S": row["source"]},
            "local_dest": {"S": row["local_dest"]},
            "local_avg": {"N": row["local_avg"]},
            "remote_dest": {"S": row["remote_dest"]},
            "remote_avg": {"N": row["remote_avg"]},
        },
    }


def send_sqs_message(message):
    if not SQS_QUEUE_URL:
        raise RuntimeError("SQS_QUEUE_URL is not configured")
    return sqs_client.send_message(
        QueueUrl=SQS_QUEUE_URL,
        MessageBody=message,
        MessageAttributes={"Method": {"StringValue": "POST", "DataType": "String"}},
    )

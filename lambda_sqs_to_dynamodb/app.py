import json
import logging
import os

import boto3
from botocore.exceptions import BotoCoreError, ClientError

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
dynamo_client = boto3.client("dynamodb")


def lambda_handler(event, context):
    """Apply SQS commands and report failed records for retry/DLQ handling."""
    failures = []
    for record in event.get("Records", []):
        try:
            payload = json.loads(record["body"], parse_float=str)
            operation = record["messageAttributes"]["Method"]["stringValue"]
            handler = {
                "DELETE": dynamo_client.delete_item,
                "POST": dynamo_client.put_item,
                "PUT": dynamo_client.update_item,
                "GET": dynamo_client.get_item,
                "GET_ALL": dynamo_client.scan,
                "BATCH_WRITE": dynamo_client.batch_write_item,
            }.get(operation)
            if handler is None:
                raise ValueError("Unsupported operation: {}".format(operation))
            handler(**payload)
            logger.info("Operation %s succeeded for %s", operation, record["messageId"])
        except (KeyError, TypeError, ValueError, BotoCoreError, ClientError) as error:
            logger.exception("Could not process SQS record %s: %s", record.get("messageId"), error)
            failures.append({"itemIdentifier": record.get("messageId")})
    return {"batchItemFailures": failures}

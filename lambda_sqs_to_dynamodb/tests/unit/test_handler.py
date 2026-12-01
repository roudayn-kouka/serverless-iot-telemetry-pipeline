from unittest.mock import patch

from ... import app


def test_lambda_handler_reports_failed_records():
    event = {
        "Records": [{
            "messageId": "bad-1",
            "body": "not-json",
            "messageAttributes": {"Method": {"stringValue": "POST"}},
        }]
    }
    result = app.lambda_handler(event, None)
    assert result == {"batchItemFailures": [{"itemIdentifier": "bad-1"}]}


def test_lambda_handler_executes_post():
    event = {
        "Records": [{
            "messageId": "ok-1",
            "body": '{"TableName":"telemetry","Item":{"id":{"S":"1"}}}',
            "messageAttributes": {"Method": {"stringValue": "POST"}},
        }]
    }
    with patch.object(app.dynamo_client, "put_item", return_value={}):
        result = app.lambda_handler(event, None)
    assert result == {"batchItemFailures": []}

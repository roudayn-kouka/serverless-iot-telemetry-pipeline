from unittest.mock import Mock, patch

from ... import app


def test_convert_message_uses_utc():
    result = app.convert_message({
        "timestamp": "0", "location": "lab", "source": "sensor",
        "local_dest": "router", "local_avg": "1.1",
        "remote_dest": "cloud", "remote_avg": "2.2",
    })
    assert result["Item"]["date"]["S"] == "1970-01-01"
    assert result["Item"]["time"]["S"] == "00:00:00"


def test_read_csv_file_parses_quoted_values():
    body = Mock()
    body.read.return_value = (
        b"timestamp,location,source,local_dest,local_avg,remote_dest,remote_avg\n"
        b'0,"lab,west",sensor,router,1.1,cloud,2.2\n'
    )
    with patch.object(app.s3_client, "get_object", return_value={"Body": body}):
        messages = app.read_csv_file("bucket", "telemetry.csv")
    assert messages[0]["Item"]["location"]["S"] == "lab,west"

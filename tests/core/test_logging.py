import json
import logging
from uuid import uuid4

import pytest

from app.core.logging import JsonFormatter

pytestmark = pytest.mark.unit


def test_json_logs_keep_extra_fields_and_the_traceback() -> None:
    job = uuid4()
    try:
        raise RuntimeError("boom")
    except RuntimeError as error:
        record = logging.makeLogRecord(
            {
                "name": "app",
                "levelname": "ERROR",
                "msg": "[parse] %s",
                "args": ("failed",),
                "exc_info": (RuntimeError, error, error.__traceback__),
            }
        )
    record.__dict__.update({"stage": "parse", "job_id": job})

    entry = json.loads(JsonFormatter().format(record))

    assert entry["message"] == "[parse] failed"
    assert entry["stage"] == "parse"
    assert entry["job_id"] == str(job)
    assert "RuntimeError: boom" in entry["exception"]
    assert "args" not in entry
    assert "exc_info" not in entry

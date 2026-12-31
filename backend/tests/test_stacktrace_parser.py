import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.parsers.stacktrace_parser import parse_stack_trace
from main import app

DATASET = Path(__file__).resolve().parents[2] / "datasets" / "incidents.jsonl"
INCIDENTS = [json.loads(line) for line in DATASET.read_text().splitlines()]
client = TestClient(app)


def test_dataset_size():
    assert len(INCIDENTS) == 12


@pytest.mark.parametrize("incident", INCIDENTS, ids=lambda i: i["incident_id"])
def test_dataset_traces(incident):
    parsed = parse_stack_trace(incident["stack_trace"])

    assert parsed.is_complete
    assert parsed.exception_type == incident["error_type"]
    assert parsed.error_message == incident["error_message"]
    assert len(parsed.frames) == incident["stack_trace"].count('  File "')


def test_chained_exceptions_use_the_last_one():
    text = """Traceback (most recent call last):
  File "a.py", line 1, in first
KeyError: 'x'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "b.py", line 2, in second
ValueError: bad
"""
    parsed = parse_stack_trace(text)
    assert parsed.exception_type == "ValueError"
    assert [f.file for f in parsed.frames] == ["b.py"]


def test_surrounding_log_lines_are_ignored():
    text = """2026-12-31 10:00:00 INFO starting
Traceback (most recent call last):
  File "a.py", line 3, in run
sqlalchemy.exc.OperationalError: connection refused
2026-12-31 10:00:01 INFO shutting down
"""
    parsed = parse_stack_trace(text)
    assert parsed.exception_type == "sqlalchemy.exc.OperationalError"
    assert parsed.error_message == "connection refused"


def test_truncated_trace():
    parsed = parse_stack_trace('  File "a.py", line 3, in run\n    x()')
    assert len(parsed.frames) == 1
    assert parsed.exception_type is None
    assert not parsed.is_complete


def test_message_only():
    parsed = parse_stack_trace("KeyError: 'id'")
    assert parsed.exception_type == "KeyError"
    assert not parsed.is_complete


def test_api():
    ok = client.post("/api/errors/parse", json={"text": "ValueError: bad"})
    assert ok.status_code == 200
    assert ok.json()["exception_type"] == "ValueError"
    assert client.post("/api/errors/parse", json={"text": "all good"}).status_code == 422
    assert client.post("/api/errors/parse", json={"text": ""}).status_code == 422

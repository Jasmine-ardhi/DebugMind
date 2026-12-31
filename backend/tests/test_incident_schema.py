import pytest
from pydantic import ValidationError

from app.schemas.incident import Incident

VALID = dict(
    incident_id="INC-001", split="dev", source="synthetic",
    repository="sample_shop", error_type="KeyError", error_message="'x'",
    stack_trace="Traceback ...", expected_file="shop/pricing.py",
    expected_line=5, expected_function="order_total",
    root_cause="Wrong setting name", test_command="pytest",
)


def test_valid_incident():
    assert Incident(**VALID).expected_line == 5


def test_line_must_be_positive():
    with pytest.raises(ValidationError):
        Incident(**{**VALID, "expected_line": 0})

from typing import Literal

from pydantic import BaseModel, Field


class Incident(BaseModel):
    incident_id: str
    split: Literal["dev", "heldout"]      # never tune against "heldout"
    source: Literal["synthetic", "bugsinpy"]
    repository: str
    error_type: str
    error_message: str
    stack_trace: str
    expected_file: str                    # where the root cause is
    expected_line: int = Field(ge=1)
    expected_function: str
    root_cause: str
    test_command: str

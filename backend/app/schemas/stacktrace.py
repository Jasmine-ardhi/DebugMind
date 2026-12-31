from pydantic import BaseModel, Field


class Frame(BaseModel):
    file: str
    line: int
    function: str


class ParsedError(BaseModel):
    exception_type: str | None = None
    error_message: str = ""
    frames: list[Frame] = []       # outermost first; the last one raised
    is_complete: bool = False      # found both frames and an exception line


class ErrorSubmission(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)

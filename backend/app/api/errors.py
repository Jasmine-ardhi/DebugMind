from fastapi import APIRouter, HTTPException

from app.parsers.stacktrace_parser import parse_stack_trace
from app.schemas.stacktrace import ErrorSubmission, ParsedError

router = APIRouter(prefix="/api/errors")


@router.post("/parse", response_model=ParsedError)
def parse_error(submission: ErrorSubmission) -> ParsedError:
    parsed = parse_stack_trace(submission.text)
    if not parsed.frames and parsed.exception_type is None:
        raise HTTPException(422, "No Python traceback or exception found")
    return parsed

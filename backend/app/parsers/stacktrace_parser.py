"""Parse Python tracebacks. Plain text processing: nothing is executed."""

import re

from app.schemas.stacktrace import Frame, ParsedError

HEADER = "Traceback (most recent call last):"
FRAME = re.compile(r'^\s*File "(?P<file>.+?)", line (?P<line>\d+)(?:, in (?P<function>.+))?$')
EXCEPTION = re.compile(r"^(?P<type>(?:\w+\.)*[A-Z]\w*)(?::\s?(?P<message>.*))?$")
LOG_LINE = re.compile(r"^(\d{4}-\d{2}-\d{2}|(DEBUG|INFO|WARNING|ERROR|CRITICAL)\b)")


def parse_stack_trace(text: str) -> ParsedError:
    lines = [line.rstrip() for line in text.splitlines()]

    # With chained exceptions, the last traceback is the one that surfaced
    headers = [i for i, line in enumerate(lines) if line.strip() == HEADER]
    if headers:
        lines = lines[headers[-1] + 1 :]

    frames: list[Frame] = []
    last_frame = -1
    for i, line in enumerate(lines):
        if match := FRAME.match(line):
            frames.append(
                Frame(
                    file=match["file"],
                    line=int(match["line"]),
                    function=match["function"] or "<unknown>",
                )
            )
            last_frame = i

    result = ParsedError(frames=frames)
    for i in range(last_frame + 1, len(lines)):
        match = EXCEPTION.match(lines[i])
        if not match or LOG_LINE.match(lines[i]):
            continue
        # Without frames, only accept names that clearly look like exceptions
        if not frames and not match["type"].endswith(("Error", "Exception")):
            continue
        message = [match["message"] or ""]
        for extra in lines[i + 1 :]:
            if not extra or LOG_LINE.match(extra):
                break
            message.append(extra)
        result.exception_type = match["type"]
        result.error_message = "\n".join(message)
        break

    result.is_complete = bool(frames and result.exception_type)
    return result

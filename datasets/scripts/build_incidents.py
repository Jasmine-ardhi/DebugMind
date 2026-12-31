"""Create incidents by planting one bug at a time in a copy of sample_shop."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DATASETS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DATASETS.parent / "backend"))

from app.schemas.incident import Incident  # noqa: E402

COMMAND = ["-m", "pytest", "-q", "-x", "--tb=native", "-p", "no:cacheprovider"]


def run_tests(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, *COMMAND], cwd=repo, capture_output=True, text=True, timeout=60
    )


def extract_trace(output: str, repo: Path) -> str:
    """Keep only our project's frames and the error line, with relative paths."""
    lines = output[output.rindex("Traceback (most recent call last):"):].splitlines()
    trace, keep = [lines[0]], False
    for line in lines[1:]:
        if line.startswith('  File "'):
            keep = line.startswith(f'  File "{repo}/')
        elif not line.startswith(" "):
            trace.append(line)  # the "SomeError: message" line
            break
        if keep:
            trace.append(line.replace(f"{repo}/", ""))
    return "\n".join(trace).replace(f"{repo}/", "")


def build(bug: dict, workdir: Path) -> Incident:
    repo = workdir / bug["id"]
    shutil.copytree(
        DATASETS / "sample_shop", repo,
        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
    )
    if run_tests(repo).returncode != 0:
        raise RuntimeError("tests fail before the bug is added")

    target = repo / bug["file"]
    source = target.read_text()
    if source.count(bug["old"]) != 1:
        raise RuntimeError(f"{bug['id']}: 'old' text must appear exactly once")
    line = source[: source.index(bug["old"])].count("\n") + 1
    target.write_text(source.replace(bug["old"], bug["new"]))

    result = run_tests(repo)
    if result.returncode == 0:
        raise RuntimeError(f"{bug['id']}: the tests did not catch this bug")

    output = result.stdout
    if result.returncode == 2:  # pytest could not even import the tests
        output = subprocess.run(
            [sys.executable, "-c", "import tests.test_orders"],
            cwd=repo, capture_output=True, text=True, timeout=60,
        ).stderr
    trace = extract_trace(output, repo)
    error_type, _, message = trace.splitlines()[-1].partition(": ")
    return Incident(
        incident_id=bug["id"], split=bug["split"], source="synthetic",
        repository="sample_shop", error_type=error_type, error_message=message,
        stack_trace=trace, expected_file=bug["file"], expected_line=line,
        expected_function=bug["function"], root_cause=bug["cause"],
        test_command="pytest",
    )


def main() -> None:
    bugs = [
        {**bug, "split": split}
        for split, name in [("dev", "bugs.json"), ("heldout", "bugs_heldout.json")]
        for bug in json.loads((DATASETS / name).read_text())
    ]
    with tempfile.TemporaryDirectory() as tmp:
        incidents = [build(bug, Path(tmp).resolve()) for bug in bugs]
    out = DATASETS / "incidents.jsonl"
    out.write_text("".join(i.model_dump_json() + "\n" for i in incidents))
    for i in incidents:
        print(f"{i.incident_id}  {i.split:<8} {i.error_type:<16} cause: {i.expected_file}:{i.expected_line}")
    print(f"Wrote {len(incidents)} incidents to {out.name}")


if __name__ == "__main__":
    main()

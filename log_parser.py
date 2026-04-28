import re


def parse_log(log: str) -> dict[str, str]:
    """Parse test runner output into per-test results.

    Args:
        log: Full stdout+stderr output of `bash run_test.sh 2>&1`.

    Returns:
        Dict mapping test_id to status.
        - test_id: pytest native format (e.g. "tests/foo.py::TestClass::test_func[param]")
        - status: one of "PASSED", "FAILED", "SKIPPED", "ERROR"
        - Must include ALL tests that appear in the output, not just failures.
    """
    results = {}
    # Strip ANSI escape codes
    log = re.sub(r"\x1b\[[0-9;]*m", "", log)

    for line in log.splitlines():
        line = line.strip()

        # Match inline pytest results: "test_id STATUS [ XX%]"
        # The test_id starts with a path containing :: and the status is followed by optional whitespace and [ XX%]
        m = re.match(
            r"^(\S+::\S+.*?)\s+(PASSED|FAILED|SKIPPED|ERROR)\s+\[\s*\d+%\]",
            line,
        )
        if m:
            test_id = m.group(1).strip()
            status = m.group(2)
            results[test_id] = status
            continue

        # Match collection errors: "ERROR file.py" (no ::)
        m = re.match(r"^ERROR\s+(.*\.py)(?:\s|$)", line)
        if m and "::" not in m.group(1):
            results[m.group(1)] = "ERROR"

    return results


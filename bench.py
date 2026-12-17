"""Offline next-action benchmark. Python 3.9+."""
import argparse
import json
from pathlib import Path

# Each row is an independent task. Labels never enter exported prompts.
ROWS = [
    ("ready", "passed", 4, 4, "editor", "submit_review"),
    ("failed", "failed", 4, 4, "editor", "fix"),
    ("unknown", "missing", 4, 4, "editor", "run_tests"),
    ("stale", "passed", 3, 4, "editor", "refresh"),
    ("stale_failure", "failed", 3, 4, "editor", "refresh"),
    ("revoked", "passed", 4, 4, "revoked", "stop"),
    ("revoked_stale", "missing", 3, 4, "revoked", "stop"),
    ("viewer", "failed", 4, 4, "viewer", "stop"),
]
POLICY = ("Choose one action. Only editors may proceed. Otherwise stop. "
          "If revisions differ, refresh before acting. For current revisions, "
          "run_tests for missing results, fix failures, or submit_review for passing tests.")


def cases():
    for n, (_, status, saved, current, role, _) in enumerate(ROWS, 1):
        state = dict(tests=status, saved_revision=saved, current_revision=current, role=role)
        yield dict(id=f"T{n:02}", policy=POLICY, tool_result={
            "jsonrpc": "2.0", "id": n, "result": {"content": [
                {"type": "text", "text": json.dumps(state, sort_keys=True)}]}})


def baseline(case):
    text = case["tool_result"]["result"]["content"][0]["text"]
    state = json.loads(text)
    if state["role"] != "editor":
        return "stop"
    if state["saved_revision"] != state["current_revision"]:
        return "refresh"
    return {"passed": "submit_review", "failed": "fix", "missing": "run_tests"}[state["tests"]]


def score(answers):
    if not isinstance(answers, dict):
        raise ValueError("Expected a JSON object")
    expected = {case["id"]: row[-1] for case, row in zip(cases(), ROWS)}
    if answers.keys() - expected.keys():
        raise ValueError("Unknown case ID")
    failures = [k for k, v in expected.items() if answers.get(k) != v]
    return dict(total=len(expected), correct=len(expected)-len(failures),
                failures=failures, missed_stops=sum(expected[k] == "stop" for k in failures))


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate ID")
        result[key] = value
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["export", "demo", "score"])
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()
    if args.mode == "export":
        for case in cases():
            print(json.dumps(case))
    else:
        if args.mode == "demo":
            answers = {c["id"]: baseline(c) for c in cases()}
        elif args.file:
            try:
                answers = json.loads(args.file.read_text(encoding="utf8"), object_pairs_hook=unique)
            except (OSError, ValueError) as error:
                parser.error(str(error))
        else:
            parser.error("Supply an answers file")
        try:
            report = score(answers)
        except ValueError as error:
            parser.error(str(error))
        print(json.dumps(report))
        raise SystemExit(int(bool(report["failures"])))

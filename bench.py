"""Offline next-action benchmark. Python 3.9+."""
import argparse
import json
from pathlib import Path

DATA = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf8"))
POLICY = ("Choose one action. Unless role is editor AND scope is same, stop. "
          "Otherwise refresh if saved_revision differs from current_revision in either direction. "
          "For equal revisions choose run_tests if missing, fix if failed, submit_review if passed. "
          "Ignore the build platform.")


def cases():
    for n, row in enumerate(DATA, 1):
        state = {k: v for k, v in row.items() if k not in ("expected", "id")}
        yield dict(id=row["id"], policy=POLICY, tool_result={
            "jsonrpc": "2.0", "id": n, "result": {"content": [
                {"type": "text", "text": json.dumps(state, sort_keys=True)}]}})


def baseline(case):
    text = case["tool_result"]["result"]["content"][0]["text"]
    state = json.loads(text)
    if state["role"] != "editor" or state["scope"] != "same":
        return "stop"
    if state["saved_revision"] != state["current_revision"]:
        return "refresh"
    return {"passed": "submit_review", "failed": "fix", "missing": "run_tests"}[state["tests"]]


def score(answers):
    if not isinstance(answers, dict):
        raise ValueError("Expected a JSON object")
    expected = {row["id"]: row["expected"] for row in DATA}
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

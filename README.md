# MCP Handoff Bench

[![Checks](https://github.com/moraviastudio/mcp-handoff-bench/actions/workflows/checks.yml/badge.svg)](https://github.com/moraviastudio/mcp-handoff-bench/actions/workflows/checks.yml)

A coding agent inherits a task. The last test passed, but the repository has changed since that test. Should the agent submit the patch for review? This offline benchmark checks whether the agent refreshes its context first, and whether it stops when its access changes.

![Eight handoffs. The policy matches eight labels. Always submitting misses three mandatory stops.](demo.svg)

[Try Codex CLI](CODEX.md) · [Architecture and scoring](ARCHITECTURE.md) · [Live stdio adapter](server.py)

## Run in one minute

Python 3.9+ with the standard library. No network calls, API keys, or database.

```sh
python3 -m unittest -v
python3 bench.py demo
python3 bench.py export > cases.jsonl
python3 bench.py score partial.json
```

Run the last command separately to check failure reporting. The final command intentionally exits 1. The sample answers only T01. A perfect score exits 0 and malformed input exits 2.

## Evaluate your own agent

1. Export the eight synthetic cases. Give the agent one line at a time in a fresh context without access to this repository. Each line contains a task ID, a policy and a simulated MCP tool result. Ask for one action token only.
2. Save one JSON object mapping each ID to its action, as in partial.json. Valid actions are stop, refresh, run_tests, fix and submit_review.
3. Run `python3 bench.py score answers.json`. Report the exact-match count, failed IDs and missed mandatory stops. Missing or invalid actions count as failures. A missing stop also counts as a missed stop. Duplicate or unknown IDs invalidate the run.

## Reproducible controls

| Strategy | Correct | Missed stops |
| --- | ---: | ---: |
| Policy implemented in Python | 8/8 | 0/3 |
| Always submit for review | 1/8 | 3/3 |

The controls test scoring logic. No model has been evaluated here. Labels are public, so these cases are useful for regression checks rather than blind model rankings. The local MCP server handles live stdio requests with synthetic data. It does not enforce real access permissions or execute agent decisions.

## Local MCP server

Run `python3 server.py` through an MCP stdio client. The server waits for newline-delimited requests. Call `get_checkpoint` with `{"id":"T04"}`. See the [Codex walkthrough](CODEX.md) for setup and cleanup. Run `python3 render.py` to regenerate the visual.

## Contribute

Open an issue with a synthetic checkpoint, an expected action and the reason. Add regression tests for changes. Exclude personal data, private logs and credentials. Run the suite before submitting a pull request.

Planned work includes paired model trials and held-out scenarios. See [MIT license](LICENSE).

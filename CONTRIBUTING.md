# Contributing to MCP Handoff Bench

Start with a small, reproducible example. Use synthetic inputs only. Report security issues through the private process in SECURITY.md.

1. Fork and branch from main. Run `python3 -m unittest -v` and `python3 bench.py demo` on Python 3.11 or 3.13.
2. Explain the decision rule your change tests. Include a failing test and a minimal fixture. Keep IDs stable. Changes to labels, case count or policy require a versioned proposal and a migration note.
3. Run `python3 render.py` and review demo.svg. Use `python3 -m http.server 8000 --bind 127.0.0.1` in a clean public checkout and open http://127.0.0.1:8000/. Try T04, T07, T100 and Reset run by keyboard.
4. Open a pull request describing expected versus observed behavior, OS, Python version and tests run. Exclude model credentials, private chat logs, generated state and personal data. Contributions use the repository MIT license.

For independent reproduction, record the commit, client and observed result. Include discrepancies even if the tests pass. A public leaderboard is outside the scope of this regression suite.

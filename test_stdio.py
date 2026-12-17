"""Drive a real child process over pipes without network access."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

import bench


def request(method, **params):
    return dict(jsonrpc="2.0", id=7, method=method, params=params)


def run(*messages):
    body = "".join((m if isinstance(m, str) else json.dumps(m)) + "\n" for m in messages)
    result = subprocess.run([sys.executable, "server.py"],
                            cwd=Path(__file__).parent, input=body, capture_output=True,
                            text=True, check=True, timeout=5)
    return [json.loads(line) for line in result.stdout.splitlines()]


START = [request("initialize", protocolVersion="2025-06-18", capabilities={},
                 clientInfo={"name": "test", "version": "1"}),
         dict(jsonrpc="2.0", method="notifications/initialized")]


def call(**args):
    return request("tools/call", name="get_checkpoint", arguments=args)


class Transport(unittest.TestCase):
    def test_round_trip(self):
        start, listing, *answers = run(*START, request("tools/list"),
                                       *(call(id=c["id"]) for c in bench.cases()))
        self.assertEqual(start["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual([t["name"] for t in listing["result"]["tools"]], ["get_checkpoint"])
        self.assertEqual([json.loads(a["result"]["content"][0]["text"]) for a in answers],
                         list(bench.cases()))

    def test_invalid_input(self):
        replies = run(*START, call(id="T00"), call(id=[]), call(id="T01", extra=True),
                      request("tools/call", name="save", arguments={}), request("unknown"))
        self.assertEqual([a["error"]["code"] for a in replies[1:]], [-32602]*4 + [-32601])

    def test_recovery(self):
        replies = run("{", [], call(id="T01"), *START, request("ping"))
        self.assertEqual([a["error"]["code"] for a in replies[:3]], [-32700, -32600, -32002])
        self.assertEqual(replies[-1]["result"], {})

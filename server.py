"""Read-only MCP stdio adapter for synthetic handoff cases."""
import json
import sys

from bench import cases

VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
DATA = {case["id"]: case for case in cases()}
TOOL = dict(name="get_checkpoint", description="Read a synthetic task and its next-action policy.",
            inputSchema={"type": "object", "required": ["id"], "additionalProperties": False,
                         "properties": {"id": {"type": "string", "enum": list(DATA)}}},
            annotations={"readOnlyHint": True, "openWorldHint": False})


def error(code, message):
    return {"error": {"code": code, "message": message}}


class Session:
    def __init__(self):
        self.started = self.ready = False

    def handle(self, req):
        if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
            return dict(jsonrpc="2.0", id=None, **error(-32600, "Invalid request"))
        method = req["method"]
        if "id" not in req:
            if self.started and method == "notifications/initialized":
                self.ready = True
            return None
        if type(req["id"]) not in (str, int):
            return dict(jsonrpc="2.0", id=None, **error(-32600, "Invalid request ID"))
        params = req.get("params", {})
        answer = self.dispatch(method, params) if isinstance(params, dict) else error(-32602, "Expected object")
        return dict(jsonrpc="2.0", id=req["id"], **answer)

    def dispatch(self, method, params):
        if method == "ping":
            return {"result": {}}
        if method == "initialize" and not self.started:
            version = params.get("protocolVersion")
            if not isinstance(version, str):
                return error(-32602, "Missing protocolVersion")
            self.started = True
            return {"result": dict(protocolVersion=version if version in VERSIONS else VERSIONS[0],
                                   capabilities={"tools": {}},
                                   serverInfo=dict(name="handoff-bench", version="0.2.0"))}
        if not self.ready:
            return error(-32002, "Initialize first")
        if method == "tools/list":
            return {"result": {"tools": [TOOL]}}
        if method != "tools/call":
            return error(-32601, "Unknown method")
        args = params.get("arguments")
        if (params.get("name") != TOOL["name"] or not isinstance(args, dict)
                or set(args) != {"id"} or not isinstance(args["id"], str) or args["id"] not in DATA):
            return error(-32602, "Expected get_checkpoint with one valid case ID")
        payload = json.dumps(DATA[args["id"]])
        return {"result": {"content": [{"type": "text", "text": payload}]}}


if __name__ == "__main__":
    session = Session()
    for line in sys.stdin.buffer:
        try:
            response = session.handle(json.loads(line))
        except (ValueError, RecursionError):
            response = dict(jsonrpc="2.0", id=None, **error(-32700, "Parse error"))
        if response is not None:
            print(json.dumps(response), flush=True)

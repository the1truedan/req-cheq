"""What may and may not clear the REQ-CHEQ gate. Run: python3 tests/test_gate.py"""
import contextlib, importlib.util, io, os, sys, tempfile
os.environ["HOME"] = tempfile.mkdtemp()
sp = importlib.util.spec_from_file_location("rq", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../scripts/reqcheq.py")); rq = importlib.util.module_from_spec(sp); sp.loader.exec_module(rq)
P = "could the garage camera stream with a drone for Hangar 12"
def fresh(p=P): rq.turn_start({"session_id": "t", "prompt": p})
def go(tag="", tool="Bash", **k):
    with contextlib.redirect_stderr(io.StringIO()): return rq.bump({"session_id": "t", "tool_name": tool, "tool_input": {"command": f"ls # req-cheq: {tag}" if tag else "ls"}, **k})
def search(q, hits=1): rq.seen({"session_id": "t", "tool_name": "mcp__agentsview__search_content", "tool_input": {"pattern": q}, "tool_response": {"matches": [{"session_id": "abc", "ordinal": 3}] * hits}})
def opened(): rq.seen({"session_id": "t", "tool_name": "mcp__agentsview__get_messages", "tool_input": {"session_id": "abc"}})
fresh(); assert go() == 2 and go(tool="WebSearch") == 2
fresh(); assert go("checked 3d0052d1 hit") == 2
fresh(); search("garage camera drone"); assert go() == 2; opened(); assert go() == 0
fresh(); opened(); assert go() == 2
fresh(); search("weather tomorrow"); opened(); assert go() == 2
fresh(); search("garage camera drone", 0); assert go() == 0
fresh(); assert go("new kettle") == 2 and go("new hangar drone view") == 0
fresh(); assert go(agent_id="sub") == 0
# 0.8.0: the plugin-bundled AgentsView MCP server's tool names clear the gate too, and the hook matcher sees them
B = "mcp__plugin_req-cheq_agentsview__"
fresh(); rq.seen({"session_id": "t", "tool_name": B + "search_content", "tool_input": {"pattern": "garage camera drone"}, "tool_response": {"matches": [{"session_id": "abc"}]}}); assert go() == 2
rq.seen({"session_id": "t", "tool_name": B + "get_messages", "tool_input": {"session_id": "abc"}}); assert go() == 0
import json, re
m = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../hooks/hooks.json")))["hooks"]["PostToolUse"][0]["matcher"]
assert re.fullmatch(m, "mcp__agentsview__get_messages") and re.fullmatch(m, B + "get_messages") and not re.fullmatch(m, "mcp__other__get_messages")
# 0.8.0: pre-rename REQCHEX_* settings still apply when REQCHEQ_* is unset
os.environ["REQCHEX_OWNER"] = "old"; assert rq._env("OWNER", "user") == "old"; os.environ["REQCHEQ_OWNER"] = "new"; assert rq._env("OWNER", "user") == "new"
rq.get = lambda u: {}; fresh(); assert go("agentsview down") == 2
def boom(u): raise OSError
rq.get = boom; fresh(); assert go("agentsview down") == 0
import urllib.error
def teapot(u): raise urllib.error.HTTPError(u, 500, "x", {}, None)
rq.get = teapot; fresh(); assert go("agentsview down") == 2
rq.GATE = False; fresh(); assert go() == 0
print("17 gate checks OK")

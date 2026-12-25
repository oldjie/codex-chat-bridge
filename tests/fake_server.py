"""Offline App Server stand-in. No account or local history access."""

import json
import sys
import time


def send(**msg):
    print(json.dumps(msg), flush=True)


for line in sys.stdin:
    req = json.loads(line)
    method = req.get("method")
    p = req.get("params", {})
    if method == "initialized":
        continue
    if method == "initialize":
        result = {}
    elif method == "account/read":
        result = {"account": {"type": "chatgpt"}}
    elif method == "thread/list":
        assert p["currentAccountOnly"] and p["sortKey"] == "updated_at"
        result = {"data": [{"id": "demo", "name": "Example"},
                           {"id": "second", "preview": "private text"}][:p["limit"]]}
    elif method == "thread/resume":
        assert p["excludeTurns"] and p["sandbox"] == "read-only" and p["approvalPolicy"] == "never"
        target = p["threadId"]
        result = {"thread": {"id": "other" if target == "mismatch" else target,
                             "status": {"type": "active" if target == "busy" else "idle"}},
                  "sandbox": {"type": "workspaceWrite" if target == "unsafe" else "readOnly"}}
    elif method == "thread/turns/list":
        result = {"data": [{"status": "inProgress"}] if target == "pending" else []}
    elif method == "turn/start":
        assert p["threadId"] == target
        if target == "error":
            send(id=req["id"], error={"message": "private text"})
            continue
        if target == "timeout":
            send(id=req["id"], result={"turn": {"id": "turn"}})
            time.sleep(0.2)
            continue
        text = p["input"][0]["text"].split("\n", 1)[1]
        # The final answer can arrive before the turn/start response.
        for thread, turn, phase, value in [
            (target, "turn", "final_answer", target + ": " + text),
            ("other", "turn", "final_answer", "wrong thread"),
            (target, "old", "final_answer", "wrong turn"),
            (target, "turn", "commentary", "progress"),
        ]:
            send(method="item/completed", params={"threadId": thread, "turnId": turn,
                 "item": {"type": "agentMessage", "phase": phase, "text": value}})
        result = {"turn": {"id": "turn"}}
        send(method="turn/completed", params={"threadId": target,
             "turn": {"id": "turn", "status": "failed" if target == "failed" else "completed"}})
    else:
        raise AssertionError("Unexpected RPC method")
    send(id=req["id"], result=result)

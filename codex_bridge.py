"""Resume an existing local Codex conversation. Python 3.10+, standard library only."""

from __future__ import annotations

import argparse
import json
import math
import os
import queue
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

__all__ = ["BridgeError", "CodexBridge", "Session"]


class BridgeError(RuntimeError):
    """A local configuration, protocol or turn error. Check before retrying."""


@dataclass(frozen=True)
class Session:
    """A thread reference. Avoid logging identifiers and titles."""

    id: str = field(repr=False)
    title: str = field(repr=False)


def _executable() -> str:
    override = os.getenv("CODEX_EXE")
    if override:
        if Path(override).is_absolute() and Path(override).is_file():
            return override
        raise BridgeError("CODEX_EXE must point to an existing absolute CLI path.")
    # Avoid implicit current-directory lookup on older Windows Python versions.
    for folder in os.get_exec_path():
        folder = folder.strip('"')
        if not Path(folder).is_absolute() or Path(folder).resolve() == Path.cwd():
            continue
        candidate = Path(folder) / ("codex.exe" if os.name == "nt" else "codex")
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    if os.name == "nt":
        ps = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        query = ("[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);"
                 "Get-AppxPackage OpenAI.Codex | Select-Object -ExpandProperty InstallLocation")
        try:
            info = subprocess.run([str(ps), "-NoProfile", "-NonInteractive", "-Command", query],
                                  capture_output=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            pass
        else:
            for folder in info.stdout.decode("utf-8-sig", "replace").splitlines():
                candidate = Path(folder) / "app/resources/codex.exe"
                if candidate.is_absolute() and candidate.is_file():
                    return str(candidate)
    raise BridgeError("Codex CLI not found. Set CODEX_EXE to its trusted absolute path.")


class _RPC:
    """One JSON line per message. Notifications can precede their RPC response."""

    def __init__(self, proc):
        self.proc = proc
        self.inbox = queue.Queue()
        self.pending = []
        self.seq = 0
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def _read(self):
        try:
            for line in self.proc.stdout:
                msg = json.loads(line)
                if not isinstance(msg, dict):
                    break
                self.inbox.put(msg)
        except (ValueError, OSError):
            pass
        finally:
            self.inbox.put(None)

    def send(self, msg):
        data = (json.dumps(msg) + "\n").encode()
        self.proc.stdin.write(data)
        self.proc.stdin.flush()

    def _take(self, end):
        remaining = end - time.monotonic()
        if remaining > 0:
            try:
                msg = self.inbox.get(timeout=remaining)
            except queue.Empty:
                pass
            else:
                if msg is None:
                    raise BridgeError("App Server stopped or sent invalid JSON. Check your CLI version.")
                if "method" in msg and "id" in msg:
                    # Never grant tool approvals or provide secrets on server request.
                    self.send({"id": msg["id"], "error": {"code": -32601, "message": "Unsupported"}})
                return msg
        raise BridgeError("Timed out. Check the original conversation before retrying.")

    def call(self, method, **params):
        self.seq += 1
        self.send({"method": method, "id": self.seq, "params": params})
        end = time.monotonic() + 60
        while True:
            msg = self._take(end)
            if "method" in msg:
                if msg["method"] in ("item/completed", "turn/completed"):
                    self.pending.append(msg)
            elif msg.get("id") == self.seq:
                if "error" in msg or not isinstance(msg.get("result"), dict):
                    raise BridgeError(f"{method} failed. Check CLI compatibility and session access.")
                return msg["result"]

    def answer(self, thread_id, turn_id, timeout):
        end = time.monotonic() + timeout
        answer = ""
        while True:
            msg = self.pending.pop(0) if self.pending else self._take(end)
            p = msg.get("params") or {}
            if p.get("threadId") != thread_id:
                continue
            if msg.get("method") == "item/completed" and p.get("turnId") == turn_id:
                item = p["item"]
                if item["type"] == "agentMessage" and item.get("phase") in (None, "final_answer"):
                    answer = item["text"]
            if msg.get("method") == "turn/completed" and p["turn"]["id"] == turn_id:
                if p["turn"]["status"] == "completed" and answer.strip():
                    return answer
                raise BridgeError("No completed text answer. Check the original conversation.")


@contextmanager
def _server():
    cmd = [_executable(), "app-server", "--listen", "stdio://",
           "--disable", "shell_tool", "--disable", "unified_exec",
           "--disable", "apps", "-c", "agents.enabled=false", "--disable", "multi_agent_v2",
           "-c", 'web_search="disabled"']
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL)
    except OSError:
        raise BridgeError("Cannot start the Codex CLI. Check CODEX_EXE.") from None
    rpc = _RPC(proc)
    try:
        rpc.call("initialize", clientInfo={"name": "codex_chat_bridge", "title": "Codex Chat Bridge",
                                           "version": "1.0.0"})
        rpc.send({"method": "initialized"})
        account = rpc.call("account/read").get("account") or {}
        if account.get("type") != "chatgpt":
            raise BridgeError("Sign in to the local Codex CLI with ChatGPT first.")
        yield rpc
    except (OSError, KeyError, TypeError, AttributeError, IndexError):
        raise BridgeError("Unexpected App Server response. Check the original conversation.") from None
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        rpc.reader.join(timeout=2)
        if not rpc.reader.is_alive():
            proc.stdout.close()


class CodexBridge:
    """Synchronous client for one user. Each operation starts its own App Server."""

    def __init__(self, thread_id: str | None = None, *, timeout: float = 300):
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be finite and positive")
        self.timeout = timeout
        self._lock = threading.Lock()
        self._thread_id = None
        if thread_id is not None:
            self.select_session(thread_id)

    @property
    def thread_id(self) -> str | None:
        return self._thread_id

    def list_sessions(self, limit: int = 20) -> list[Session]:
        """Return recent titles without falling back to raw message previews."""
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("limit must be an integer from 1 to 100")
        with _server() as rpc:
            data = rpc.call("thread/list", currentAccountOnly=True, limit=limit,
                            sortKey="updated_at")["data"]
            return [Session(t["id"], t.get("name") or "(untitled)") for t in data]

    def select_session(self, thread_id: str | None = None) -> str:
        """Use a known ID or prompt locally. Access is checked by Codex on resume."""
        if thread_id is None:
            sessions = self.list_sessions()
            if not sessions:
                raise BridgeError("Create a non-sensitive test conversation in Codex first.")
            for i, session in enumerate(sessions, 1):
                title = "".join(c for c in session.title if c.isprintable())[:52]
                print(f"{i:2}  {title}  …{session.id[-6:]}")
            choice = input("Session number (Enter to cancel) > ").strip()
            if choice not in {str(i) for i in range(1, len(sessions) + 1)}:
                raise BridgeError("No session selected.")
            thread_id = sessions[int(choice) - 1].id
        if not isinstance(thread_id, str) or not thread_id.strip():
            raise ValueError("thread_id must be a non-empty string")
        with self._lock:
            self._thread_id = thread_id.strip()
            return self._thread_id

    def ask(self, question: str) -> str:
        """Append a real turn to the selected thread and return its final text."""
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-empty string")
        if not self._lock.acquire(False):
            raise BridgeError("Another turn is running on this bridge.")
        try:
            target = self._thread_id
            if not target:
                raise BridgeError("Call select_session() first.")
            with _server() as rpc:
                state = rpc.call("thread/resume", threadId=target, excludeTurns=True,
                                 sandbox="read-only", approvalPolicy="never")
                if state["thread"]["id"] != target or state["sandbox"]["type"] != "readOnly":
                    raise BridgeError("Unexpected thread or sandbox. Stopped before sending.")
                if state["thread"]["status"]["type"] == "active":
                    raise BridgeError("The selected thread is busy.")
                latest = rpc.call("thread/turns/list", threadId=target, limit=1,
                                  itemsView="summary")["data"]
                if latest and latest[0]["status"] == "inProgress":
                    raise BridgeError("The previous turn is still running.")
                prompt = "Reply in text only. Do not use tools or access files.\n" + question.strip()
                result = rpc.call("turn/start", threadId=target,
                                  input=[{"type": "text", "text": prompt}])
                return rpc.answer(target, result["turn"]["id"], self.timeout)
        finally:
            self._lock.release()


def _main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check login and count recent sessions")
    args = parser.parse_args()
    bot = CodexBridge()
    if args.check:
        print("Codex connected. Sessions returned:", len(bot.list_sessions()))
        return
    bot.select_session()
    print("Messages will be saved to this conversation. Enter a blank line to exit.")
    while question := input("> ").strip():
        reply = bot.ask(question)
        print("".join(c for c in reply if c.isprintable() or c in "\n\t"))


if __name__ == "__main__":
    try:
        _main()
    except (KeyboardInterrupt, EOFError):
        pass
    except BridgeError as exc:
        sys.exit(str(exc))

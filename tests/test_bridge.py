import contextlib
import io
import subprocess
import sys
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import Mock, patch

from codex_bridge import BridgeError, CodexBridge
from web_demo import LocalServer

POPEN = subprocess.Popen
STUB = Path(__file__).with_name("fake_server.py")


def fake_popen(cmd, **kwargs):
    assert cmd[1:4] == ["app-server", "--listen", "stdio://"]
    return POPEN([sys.executable, "-I", str(STUB)], **kwargs)


@patch("codex_bridge._executable", lambda: "stub")
@patch("codex_bridge.subprocess.Popen", fake_popen)
class BridgeTests(unittest.TestCase):
    def test_selection_and_follow_up(self):
        bot = CodexBridge()
        out = io.StringIO()
        with patch("builtins.input", return_value="2"), contextlib.redirect_stdout(out):
            self.assertEqual(bot.select_session(), "second")
        self.assertNotIn("private text", out.getvalue())
        self.assertEqual(bot.ask("你好"), "second: 你好")
        self.assertEqual(bot.ask("next"), "second: next")

    def test_list(self):
        items = CodexBridge().list_sessions(limit=1)
        self.assertEqual([item.title for item in items], ["Example"])
        self.assertNotIn("Example", repr(items))

    def test_explicit_selection(self):
        bot = CodexBridge("demo")
        bot.select_session("second")
        self.assertEqual(bot.thread_id, "second")
        self.assertEqual(bot.ask("first\nsecond"), "second: first\nsecond")

    def test_validation(self):
        with self.assertRaises(ValueError):
            CodexBridge(timeout=0)
        bot = CodexBridge()
        with self.assertRaises(BridgeError):
            bot.ask("no target")
        with self.assertRaises(ValueError):
            bot.list_sessions(0)
        with self.assertRaises(ValueError):
            bot.ask("  ")

    def test_busy_or_unsafe_thread(self):
        for target in ("busy", "pending", "unsafe", "mismatch"):
            with self.subTest(target=target), self.assertRaisesRegex(BridgeError, "busy|running|Stopped"):
                CodexBridge(target).ask("stop")

    def test_failures_and_timeout(self):
        for target in ("error", "failed", "timeout"):
            with self.subTest(target=target), self.assertRaises(BridgeError) as caught:
                CodexBridge(target, timeout=0.05).ask("hello")
            self.assertNotIn("private text", str(caught.exception))

    def test_concurrent_turn_rejected(self):
        bot = CodexBridge("demo")
        with bot._lock, self.assertRaisesRegex(BridgeError, "Another turn"):
            bot.ask("overlap")


class WebTests(unittest.TestCase):
    def setUp(self):
        self.bot = Mock()
        self.bot.ask.return_value = "回答"
        self.server = LocalServer(self.bot)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        self.addCleanup(self.server.shutdown)
        self.headers = {"Origin": self.server.origin, "X-Local-Key": self.server.key}

    def request(self, path="/ask", body=b"text", **headers):
        with contextlib.closing(HTTPConnection(self.server.host, timeout=3)) as conn:
            conn.request("GET" if body is None else "POST", path, body, {**self.headers, **headers})
            response = conn.getresponse()
            return response.status, response.read().decode()

    def test_page_and_ask(self):
        status, page = self.request("/", None)
        self.assertEqual(status, 200)
        self.assertNotIn(self.server.key, page)
        self.assertEqual(self.request("/codex_bridge.py", None)[0], 404)
        self.assertEqual(self.request(body="你好".encode()), (200, "回答"))
        self.bot.ask.assert_called_once_with("你好")

    def test_request_guards(self):
        for headers in [{"Origin": "https://example.org"}, {"Host": "example.org"},
                        {"X-Local-Key": ""}, {"X-Local-Key": "wrong"}]:
            self.assertEqual(self.request(**headers)[0], 403)
        for body in (b"", b" ", b"\xff", b"x" * 16001):
            self.assertEqual(self.request(body=body)[0], 400)
        self.bot.ask.assert_not_called()

    def test_error_privacy(self):
        self.bot.ask.side_effect = ValueError("private text")
        status, data = self.request()
        self.assertEqual(status, 500)
        self.assertNotIn("private text", data)

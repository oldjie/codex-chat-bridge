"""Single-user browser example. Run python -X utf8 web_demo.py."""

import secrets
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from codex_bridge import BridgeError, CodexBridge


class LocalServer(ThreadingHTTPServer):
    def __init__(self, bot):
        self.bot = bot
        self.key = secrets.token_urlsafe(32)
        self.page = Path(__file__).with_name("index.html").read_bytes()
        super().__init__(("127.0.0.1", 0), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.origin = "http://" + self.host


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # No request logging.

    def reply(self, status, data=b"", kind="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; "
                         "form-action 'none'; base-uri 'none'")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host or self.path != "/":
            return self.reply(404)
        self.reply(200, self.server.page, "text/html")

    def do_POST(self):
        s = self.server
        if (self.path != "/ask" or self.headers.get("Host") != s.host
                or self.headers.get("Origin") != s.origin
                or not secrets.compare_digest(self.headers.get("X-Local-Key", "").encode(), s.key.encode())):
            return self.reply(403)
        self.connection.settimeout(15)
        try:
            n = int(self.headers["Content-Length"])
            if not 0 < n <= 16000:
                raise ValueError
            body = self.rfile.read(n)
            question = body.decode().strip()
            if len(body) != n or not question:
                raise ValueError
        except (ValueError, TypeError, OSError):
            return self.reply(400)
        try:
            answer = s.bot.ask(question)
        except BridgeError as exc:
            return self.reply(502, str(exc).encode())
        except Exception:
            return self.reply(500, b"Check the original conversation before retrying.")
        self.reply(200, answer.encode())


def main():
    bot = CodexBridge()
    bot.select_session()
    with LocalServer(bot) as server:
        url = server.origin + "/#" + server.key
        print("Local session selected. Keep the launch link private. Ctrl+C to stop.")
        if not webbrowser.open(url):
            print(url)
        server.serve_forever()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
    except BridgeError as exc:
        sys.exit(str(exc))

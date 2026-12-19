"""AI assistant -> this proxy -> Home Assistant /api/mcp. Only the tools in TOOLS can be called."""
import hmac
import json
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).parent
HA = "http://127.0.0.1:8123/api/mcp"
MAX_BODY = 64 * 1024
TOOLS = {"homeassistant__GetLiveContext", "intent__HassTurnOn", "intent__HassTurnOff", "llm__GetDateTime", "script__tv_youtube_search", "script__ac_control"}
METHODS = {"initialize", "notifications/initialized", "ping", "tools/list", "tools/call"}


def secret(name):
    return (HERE / name).read_text(encoding="utf-8-sig").strip()


class Handler(BaseHTTPRequestHandler):
    timeout = 30

    def reply(self, code, body=b"", ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply(405 if self.path.rstrip("/") == "/mcp" else 404)

    do_DELETE = do_GET

    def do_POST(self):
        key = secret("client_key.txt")
        given = self.headers.get("Authorization", "").removeprefix("Bearer ").strip() \
            or self.headers.get("X-API-Key", "")
        if not key or not hmac.compare_digest(given.encode(), key.encode()):
            return self.reply(401)
        if self.path.rstrip("/") != "/mcp":
            return self.reply(404)
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return self.reply(400)
        if not 0 < length <= MAX_BODY:
            return self.reply(413)
        try:
            msg = json.loads(self.rfile.read(length))
            method = msg["method"]
            if method not in METHODS:
                if "id" not in msg:
                    return self.reply(202)
                error = {"code": -32601, "message": "Method not found"}
                return self.reply(200, json.dumps({"jsonrpc": "2.0", "id": msg["id"], "error": error}).encode())
            if method == "tools/call" and msg["params"]["name"] not in TOOLS:
                return self.reply(403)
        except (ValueError, KeyError, TypeError):
            return self.reply(400)
        headers = {
            "Authorization": "Bearer " + secret("ha_token.txt"),
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        req = urllib.request.Request(HA, json.dumps(msg).encode(), headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                if method == "initialize":
                    out = json.loads(body)
                    out["result"]["capabilities"] = {"tools": {}}
                    body = json.dumps(out).encode()
                if method == "tools/list":
                    out = json.loads(body)
                    out["result"]["tools"] = [t for t in out["result"]["tools"] if t["name"] in TOOLS]
                    body = json.dumps(out).encode()
                self.reply(r.status, body, r.headers.get("Content-Type", "application/json"))
        except urllib.error.HTTPError as e:
            self.reply(e.code)
        except (OSError, ValueError, KeyError, TypeError):
            self.reply(502)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8787), Handler).serve_forever()

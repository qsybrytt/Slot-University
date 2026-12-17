"""Run python server.py [all|web|core|manager] [--flask]."""
import json
import sys
import os
import hmac
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from manager import check, Invalid


def dispatch(role, path, data):
    if not isinstance(data, dict):
        raise Invalid("Expected an object")
    if role == "manager":
        busy = data.get("occupied", [])
        if path != "/check" or not isinstance(busy, list) or not all(isinstance(x, str) for x in busy):
            raise Invalid("Expected /check with occupied array")
        return check(data, set(busy))
    if role == "core":
        import booking
        return booking.run(path[1:], data)
    from reception import parse, post
    mode = None
    if path == "/chat":
        data, mode = parse(data)
        path = "/check"
    if path not in ["/check", "/book", "/cancel", "/reschedule", "/list"]:
        raise Invalid("Unknown route")
    base = os.getenv("CORE_URL", "http://127.0.0.1:5051")
    result = post(base + path, data, {"X-Team-Key": os.getenv("TEAM_KEY", "")})
    if mode:
        result["parser"] = mode
    return result


def handle(role, path, raw, key):
    secret = os.getenv("TEAM_KEY", "")
    if role != "web" and secret and not hmac.compare_digest(secret, key):
        return 403, {"error": "Invalid team key"}
    try:
        if len(raw) > 8192:
            raise Invalid("Request too long")
        return 200, dispatch(role, path, json.loads(raw))
    except (ValueError, TypeError) as e:
        return 400, {"error": str(e)}
    except Exception:
        return 503, {"error": "Service unavailable. Check core, database and TEAM_KEY."}


def page(role, path):
    if role == "web" and path == "/":
        return Path(__file__).with_name("index.html").read_bytes()
    return None


def make_server(role, host, port):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body, mime):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            body = page(role, self.path)
            self.reply(200 if body else 404, body or b"Not found", "text/html; charset=utf-8")

        def do_POST(self):
            if self.headers.get_content_type() != "application/json":
                return self.send_error(415)
            size = self.headers.get("Content-Length", "")
            if not size.isdigit() or len(size) > 5 or int(size) > 8192:
                return self.send_error(413)
            status, obj = handle(role, self.path, self.rfile.read(int(size)),
                                 self.headers.get("X-Team-Key", ""))
            self.reply(status, json.dumps(obj).encode(), "application/json")
    return ThreadingHTTPServer((host, port), Handler)


def serve(role):
    host = os.getenv("BIND", "127.0.0.1")
    port = {"web": 5050, "core": 5051, "manager": 5052}[role]
    if host != "127.0.0.1" and (role == "web" or not os.getenv("TEAM_KEY")):
        sys.exit("Keep web on localhost. Set TEAM_KEY for a remote backend.")
    if role == "core":
        import booking
        booking.init()
    print(f"{role}: http://{host}:{port}", flush=True)
    if "--flask" in sys.argv:
        from flask import Flask, request
        app = Flask(__name__, static_folder=None)
        app.config["MAX_CONTENT_LENGTH"] = 8192

        @app.get("/")
        def index():
            return page(role, "/") or ("Not found", 404)

        @app.post("/<action>")
        def api(action):
            if request.mimetype != "application/json":
                return {}, 415
            status, obj = handle(role, "/" + action, request.get_data(),
                                 request.headers.get("X-Team-Key", ""))
            return obj, status
        app.run(host=host, port=port, use_reloader=False)
    else:
        make_server(role, host, port).serve_forever()


if __name__ == "__main__":
    role = next((arg for arg in sys.argv[1:] if not arg.startswith("-")), "all")
    if role == "all":
        import threading
        import booking
        booking.init()
        core = make_server("core", "127.0.0.1", 5051)
        threading.Thread(target=core.serve_forever, daemon=True).start()
        role = "web"
    serve(role)

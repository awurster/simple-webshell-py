"""Single-session, loopback-only synthetic lab. No commands or host inspection."""

import hmac
import json
import secrets
import time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

from .dashboard import dashboard_html, dashboard_csp
from .protocol import HOST, PORT, VERSION, TTL_SECONDS, MAX_REQUEST_BYTES, MAX_EVENTS, SCENARIOS

START = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate key")
        result[key] = value
    return result


class Session:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.deadline = clock() + TTL_SECONDS
        self.client_token = secrets.token_urlsafe(24)
        self.dashboard_token = secrets.token_urlsafe(24)
        self.state = "idle"
        self.used = set()
        self.events = []
        self.accepted = 0

    def expired(self):
        return self.clock() >= self.deadline

    def add(self, category, event, target, severity="info"):
        # All values are finite canned strings chosen by server logic.
        n = len(self.events)
        if n >= MAX_EVENTS:
            raise RuntimeError("Fixed scenario catalog exceeded event bound")
        self.events.append({
            "time": (START + timedelta(seconds=n)).isoformat().replace("+00:00", "Z"),
            "source": "ShellLab",
            "actor": "local-lab@example.invalid",
            "event": "shelllab." + event,
            "outcome": "SUCCESS",
            "ip": "192.0.2.44",
            "target": target,
            "category": category,
            "severity": severity,
            "id": n,
        })

    def ack(self):
        return {"v": VERSION, "status": self.state, "accepted": self.accepted, "events": len(self.events)}

    def snapshot(self):
        return {"v": VERSION, "status": self.state, "accepted": self.accepted,
                "events": list(self.events), "remaining": max(0, int(self.deadline - self.clock()))}

    def apply(self, message):
        if self.expired():
            return 401, {"error": "Consent expired"}
        if not isinstance(message, dict) or type(message.get("v")) is not int or message["v"] != VERSION:
            return 400, {"error": "Unsupported protocol"}
        kind = message.get("type")
        if kind == "start" and set(message) == {"v", "type"}:
            if self.state != "idle":
                return 409, {"error": "Session already started or stopped"}
            self.state = "active"
            self.add("Response", "session.connected", "Consented local demo connected")
        elif kind == "scenario" and set(message) == {"v", "type", "id"}:
            if self.state != "active":
                return 409, {"error": "No active session"}
            identifier = message["id"]
            if not isinstance(identifier, str) or identifier not in SCENARIOS:
                return 400, {"error": "Unsupported scenario"}
            if identifier in self.used:
                return 409, {"error": "Scenario already recorded"}
            self.used.add(identifier)
            title, observations = SCENARIOS[identifier]
            self.add("Response", "fixture.received", title)
            for category, event, target, severity in observations:
                self.add(category, event, target, severity)
        elif kind == "stop" and set(message) == {"v", "type"}:
            if self.state != "active":
                return 409, {"error": "No active session"}
            self.state = "stopped"
            self.add("Response", "session.stopped", "Consented local demo stopped")
        else:
            return 400, {"error": "Unsupported message"}
        self.accepted += 1
        return 200, self.ack()


class LabServer(HTTPServer):
    # No externally configurable host, TLS proxy or forwarding.
    allow_reuse_address = True

    def __init__(self, session, port=PORT):
        self.session = session
        super().__init__((HOST, port), Handler)
        self.timeout = 0.25

    def handle_error(self, request, client_address):
        # Do not log request content or client identifiers.
        pass


class Handler(BaseHTTPRequestHandler):
    server_version = "ShellLab"
    sys_version = ""

    def setup(self):
        self.request.settimeout(3)
        super().setup()

    def log_message(self, *_):
        # Never retain raw input, credentials or host identifiers.
        pass

    def send_body(self, status, body, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", dashboard_csp() if mime.startswith("text/html") else "default-src 'none'; frame-ancestors 'none'")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def send_error(self, code, message=None, explain=None):
        # Base handler normally reflects rejected method/path text; keep errors fixed.
        self.reply(code, {"error": "Unsupported HTTP request"})

    def reply(self, status, data):
        self.send_body(status, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def valid_host(self):
        return self.headers.get_all("Host") == [f"{HOST}:{self.server.server_port}"]

    def authorized(self, token):
        if self.server.session.expired():
            return False
        headers = self.headers.get_all("Authorization")
        if not headers or len(headers) != 1:
            return False
        value = headers[0]
        if len(value) != len(token) + 7 or not value.isascii():
            return False
        return hmac.compare_digest(value, "Bearer " + token)

    def do_GET(self):
        if not self.valid_host():
            return self.reply(403, {"error": "Loopback Host required"})
        if self.path == "/":
            if self.server.session.expired():
                return self.reply(401, {"error": "Consent expired"})
            return self.send_body(200, dashboard_html().encode("utf-8"), "text/html; charset=utf-8")
        if self.path == "/v1/dashboard":
            origin = self.headers.get_all("Origin")
            if origin not in (None, [f"http://{HOST}:{self.server.server_port}"]):
                return self.reply(403, {"error": "Cross-origin request rejected"})
            if not self.authorized(self.server.session.dashboard_token):
                return self.reply(401, {"error": "Dashboard consent required"})
            return self.reply(200, self.server.session.snapshot())
        self.reply(404, {"error": "Unknown route"})

    def do_POST(self):
        if not self.valid_host() or self.headers.get_all("Origin") is not None:
            return self.reply(403, {"error": "Local client required"})
        if self.path != "/v1/session":
            return self.reply(404, {"error": "Unknown route"})
        if not self.authorized(self.server.session.client_token):
            return self.reply(401, {"error": "Client consent required"})
        lengths = self.headers.get_all("Content-Length")
        if (self.headers.get_all("Transfer-Encoding") is not None or not lengths or len(lengths) != 1
                or len(lengths[0]) > 4 or not lengths[0].isascii() or not lengths[0].isdigit()
                or not 1 <= int(lengths[0]) <= MAX_REQUEST_BYTES):
            return self.reply(400, {"error": "Invalid body length"})
        if self.headers.get_all("Content-Type") != ["application/json"]:
            return self.reply(415, {"error": "JSON required"})
        try:
            body = self.rfile.read(int(lengths[0]))
            if len(body) != int(lengths[0]):
                raise ValueError("Incomplete body")
            message = json.loads(body.decode("utf-8"), object_pairs_hook=unique_object)
        except (ValueError, UnicodeError, RecursionError, TimeoutError):
            return self.reply(400, {"error": "Invalid JSON"})
        status, response = self.server.session.apply(message)
        self.reply(status, response)


def main():
    print("ShellLab · local synthetic telemetry server")
    print("Accepts one consented synthetic session; stops automatically after 10 minutes.")
    if input("Start on loopback only? [y/N] ").strip().lower() != "y":
        return
    session = Session()
    try:
        with LabServer(session) as server:
            print(f"Dashboard: http://{HOST}:{PORT}/")
            print("Client token:    " + session.client_token)
            print("Dashboard token: " + session.dashboard_token)
            print("Tokens expire together. Enter them only into the local lab.")
            print("Press Ctrl+C to stop.")
            while not session.expired():
                server.handle_request()
    except KeyboardInterrupt:
        pass
    except OSError:
        print("Could not start the loopback server. Check whether port 8765 is already in use.")
    print("Local lab stopped.")


if __name__ == "__main__":
    main()

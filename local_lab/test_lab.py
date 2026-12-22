"""Integration tests use only a temporary loopback port and fictional data."""

import base64
import hashlib
import http.client
import json
import threading
import unittest

from .client import exchange, LabError
from .dashboard import dashboard_html, dashboard_csp, SCRIPT, CSS
from .protocol import HOST, PORT, TTL_SECONDS, SCENARIOS, MAX_EVENTS
from .server import Session, LabServer


class LabIntegration(unittest.TestCase):
    def setUp(self):
        self.now = 50
        self.session = Session(clock=lambda: self.now)
        self.server = LabServer(self.session, port=0)
        self.port = self.server.server_port
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join(timeout=3)

    def http(self, method, path, body=None, token=None, extra=None):
        conn = http.client.HTTPConnection(HOST, self.port, timeout=3)
        headers = {}
        if body is not None:
            headers["Content-Type"] = "application/json"
        if token is not None:
            headers["Authorization"] = "Bearer " + token
        if extra:
            headers.update(extra)
        try:
            conn.request(method, path, body, headers)
            reply = conn.getresponse()
            return reply.status, reply.read(), dict(reply.getheaders())
        finally:
            conn.close()

    def post(self, payload, token=None, extra=None):
        status, content, _ = self.http("POST", "/v1/session", payload,
                                      self.session.client_token if token is None else token, extra)
        return status, json.loads(content)

    def dashboard(self, token=None):
        status, content, _ = self.http("GET", "/v1/dashboard", token=token or self.session.dashboard_token)
        return status, json.loads(content)

    def test_loopback_only_and_dashboard_controls(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.assertEqual(PORT, 8765)
        status, html, headers = self.http("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"Read-only dashboard", html)
        self.assertNotIn(self.session.client_token.encode(), html)
        self.assertNotIn(self.session.dashboard_token.encode(), html)
        self.assertEqual(headers["X-Robots-Tag"], "noindex")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["Content-Security-Policy"], dashboard_csp())
        self.assertNotIn("Access-Control-Allow-Origin", headers)
        self.assertIn("connect-src 'self'", headers["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        for value in (SCRIPT, CSS):
            hashed = base64.b64encode(hashlib.sha256(value.encode()).digest()).decode()
            self.assertIn("sha256-" + hashed, dashboard_csp())
        self.assertNotIn("http://", dashboard_html())
        self.assertNotIn("https://", dashboard_html())

    def test_start_three_scenarios_stop_and_counters(self):
        token = self.session.client_token
        self.assertEqual(exchange(token, "start", port=self.port), {"v": 1, "status": "active", "accepted": 1, "events": 1})
        for i, identifier in enumerate(SCENARIOS, 1):
            ack = exchange(token, "scenario", identifier, port=self.port)
            self.assertEqual(ack["accepted"], i + 1)
        stopped = exchange(token, "stop", port=self.port)
        self.assertEqual(stopped["accepted"], 5)
        self.assertEqual(stopped["events"], 12)
        self.assertEqual(stopped["status"], "stopped")
        status, snapshot = self.dashboard()
        self.assertEqual(status, 200)
        self.assertEqual(snapshot["status"], "stopped")
        self.assertEqual(snapshot["accepted"], 5)
        self.assertEqual(len(snapshot["events"]), 12)
        self.assertLessEqual(len(snapshot["events"]), MAX_EVENTS)
        self.assertTrue(all(e["actor"].endswith(".invalid") and e["ip"] == "192.0.2.44" for e in snapshot["events"]))
        self.assertEqual(sum(e["event"] == "shelllab.fixture.received" for e in snapshot["events"]), 3)
        self.assertEqual(snapshot["events"][-1]["event"], "shelllab.session.stopped")

    def test_separate_tokens_require_consent(self):
        payload = '{"v":1,"type":"start"}'
        self.assertEqual(self.post(payload, token="wrong")[0], 401)
        self.assertEqual(self.post(payload, token=self.session.dashboard_token)[0], 401)
        self.assertEqual(self.http("GET", "/v1/dashboard", token=self.session.client_token)[0], 401)
        self.assertEqual(self.http("GET", "/v1/dashboard")[0], 401)
        self.assertEqual(self.session.state, "idle")
        self.assertEqual(self.session.events, [])

    def test_expiry_blocks_all_access_and_messages(self):
        self.now += TTL_SECONDS
        self.assertEqual(self.post('{"v":1,"type":"start"}')[0], 401)
        self.assertEqual(self.dashboard()[0], 401)
        self.assertEqual(self.http("GET", "/")[0], 401)
        self.assertEqual(self.session.events, [])

    def test_strict_host_origin_routes_and_methods(self):
        payload = '{"v":1,"type":"start"}'
        self.assertEqual(self.post(payload, extra={"Host": "example.invalid"})[0], 403)
        self.assertEqual(self.post(payload, extra={"Origin": "http://example.invalid"})[0], 403)
        self.assertEqual(self.post(payload, extra={"Origin": f"http://{HOST}:{self.port}"})[0], 403)
        self.assertEqual(self.http("GET", "/v1/dashboard", token=self.session.dashboard_token, extra={"Origin":"http://example.invalid"})[0], 403)
        self.assertEqual(self.http("POST", "/other", payload, self.session.client_token)[0], 404)
        self.assertEqual(self.http("GET", "/v1/dashboard?token=bad", token=self.session.dashboard_token)[0], 404)
        self.assertEqual(self.http("OPTIONS", "/v1/session")[0], 501)
        self.assertEqual(self.session.events, [])

    def test_reject_unsupported_data_without_retention(self):
        token = self.session.client_token
        exchange(token, "start", port=self.port)
        for payload in [
            '{"v":true,"type":"start"}',
            '{"v":2,"type":"start"}',
            '{"v":1,"v":1,"type":"scenario","id":"file-review"}',
            '{"v":1,"type":"scenario","id":"private-value"}',
            '{"v":1,"type":"scenario","id":["file-review"]}',
            '{"v":1,"type":"scenario","id":"file-review","extra":"private-value"}',
            '{"v":1,"type":"unsupported","input":"private-value"}',
            '[]', 'null', 'broken',
            '{"v":1,"type":"stop","extra":1}',
            ' ' * 1025,
        ]:
            with self.subTest(payload=payload[:32]):
                self.assertEqual(self.post(payload)[0], 400)
        self.assertEqual(self.post('{"v":1,"type":"stop"}', extra={"Content-Type":"text/plain"})[0], 415)
        self.assertEqual(self.post('{"v":1,"type":"stop"}', extra={"Transfer-Encoding":"chunked"})[0], 400)
        self.assertEqual(self.session.accepted, 1)
        self.assertEqual(len(self.session.events), 1)
        self.assertNotIn("private-value", json.dumps(self.dashboard()[1]))
        self.assertNotIn(token, json.dumps(self.dashboard()[1]))

    def test_duplicate_and_after_stop_rejected(self):
        token = self.session.client_token
        with self.assertRaises(LabError):
            exchange(token, "scenario", "file-review", port=self.port)
        exchange(token, "start", port=self.port)
        exchange(token, "scenario", "file-review", port=self.port)
        with self.assertRaises(LabError):
            exchange(token, "scenario", "file-review", port=self.port)
        exchange(token, "stop", port=self.port)
        for kind, scenario in [("start", None), ("stop", None), ("scenario", "connection-review")]:
            with self.assertRaises(LabError):
                exchange(token, kind, scenario, port=self.port)
        self.assertEqual(self.session.accepted, 3)

    def test_client_rejects_non_catalog_actions_and_invalid_token(self):
        with self.assertRaises(LabError):
            exchange(self.session.client_token, "other", port=self.port)
        with self.assertRaises(LabError):
            exchange(self.session.client_token, "scenario", "other", port=self.port)
        with self.assertRaises(LabError):
            exchange("invalid token", "start", port=self.port)
        self.assertEqual(self.session.events, [])


if __name__ == "__main__":
    unittest.main()

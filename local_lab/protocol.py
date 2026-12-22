"""Finite synthetic telemetry protocol; no host interrogation or commands."""

HOST = "127.0.0.1"
PORT = 8765
VERSION = 1
TTL_SECONDS = 600
MAX_REQUEST_BYTES = 1024
MAX_REPLY_BYTES = 2048
MAX_EVENTS = 24

SCENARIOS = {
    "service-activity": (
        "Unexpected service activity",
        (
            ("Web", "fixture.request", "/training", "info"),
            ("Process", "fixture.process", "fictional worker → fictional helper", "notice"),
            ("Response", "fixture.alert", "Review process relationship", "notice"),
        ),
    ),
    "file-review": (
        "Unexpected file access",
        (
            ("File", "fixture.file", "/virtual/training/example.txt", "notice"),
            ("Response", "fixture.alert", "Verify fictional access authorization", "notice"),
        ),
    ),
    "connection-review": (
        "Unexpected connection alert",
        (
            ("Network", "fixture.connection", "203.0.113.8 (documentation address)", "notice"),
            ("Response", "fixture.alert", "Review fictional network evidence", "notice"),
        ),
    ),
}

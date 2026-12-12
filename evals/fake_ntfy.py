"""A fake ntfy server on 127.0.0.1 for the M2.8 check and the tests (never ntfy.sh).

It follows ntfy's documented rules for scheduled messages (docs.ntfy.sh/publish,
"Scheduled delivery", "Updating scheduled notifications", "Canceling scheduled
notifications", server v2.16.0 and later):
  - POST /<topic>/<sequence id> with an "At" header (Unix time) schedules a
    message; a delay under 10 seconds or over 3 days is refused (HTTP 400);
  - a publish with the sequence id of a message not yet delivered replaces it;
  - DELETE /<topic>/<sequence id> cancels a message not yet delivered.
Every publish and cancel is recorded with the time from `clock` (the check's
clock, not the real one): publishes [{sent, deliver, sequence, title, message,
tags}], cancels [{sent, sequence, found}]. A message is pending until the clock
reaches its delivery time. Every request's body is read before the answer, as
real ntfy does (an unread body made Windows reset the connection: WinError
10053 in test_fake_ntfy_rules). stop() closes the port (connection refused: "ntfy
down"); start() opens it again on the same port, records kept.
"""

import json
import threading
from collections.abc import Callable
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from leo.tools.reminder_tools import ZONE, ist_text

MIN_DELAY = timedelta(seconds=10)
MAX_DELAY = timedelta(days=3)


class FakeNtfy:
    """The fake server: its records, its pending messages, and start/stop."""

    # A server for `topic` with the check's `clock`; start() opens it.
    def __init__(self, topic: str, clock: Callable[[], datetime]):
        self.topic, self.clock = topic, clock
        self.publishes: list[dict] = []
        self.cancels: list[dict] = []
        self.scheduled: dict[str, dict] = {}  # sequence id -> its latest publish
        self.lock = threading.Lock()
        self.port = 0
        self.server: ThreadingHTTPServer | None = None

    # The server's base URL (no topic).
    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    # Open the port (the same one again after stop()) and serve in a thread.
    def start(self) -> None:
        self.server = ThreadingHTTPServer(("127.0.0.1", self.port), handler_for(self))
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    # Close the port: requests are refused until start().
    def stop(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    # The messages not yet delivered at the clock's time, soonest first.
    def pending(self) -> list[dict]:
        now = self.clock()
        with self.lock:
            waiting = [m for m in self.scheduled.values()
                       if datetime.fromisoformat(m["deliver"]) > now]
        return sorted(waiting, key=lambda m: m["deliver"])

    # Record a publish; returns the HTTP status.
    def publish(self, sequence: str, at: str, title: str, tags: str, message: str) -> int:
        now = self.clock()
        try:
            deliver = datetime.fromtimestamp(int(at), ZONE)
        except ValueError:
            return 400
        if not MIN_DELAY <= deliver - now <= MAX_DELAY:
            return 400
        record = {"sent": ist_text(now), "deliver": ist_text(deliver), "sequence": sequence,
                  "title": title, "message": message, "tags": tags}
        with self.lock:
            self.publishes.append(record)
            self.scheduled[sequence] = record
        return 200

    # Record a cancel; a message not yet delivered is removed. Returns the HTTP status.
    def cancel(self, sequence: str) -> int:
        now = self.clock()
        with self.lock:
            message = self.scheduled.get(sequence)
            found = message is not None and datetime.fromisoformat(message["deliver"]) > now
            if found:
                del self.scheduled[sequence]
            self.cancels.append({"sent": ist_text(now), "sequence": sequence, "found": found})
        return 200


# The request handler class bound to one fake server.
def handler_for(fake: FakeNtfy) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        """POST and DELETE on /<topic>/<sequence id>; anything else is 404."""

        # The sequence id of the path, or None when it is not /<topic>/<id>.
        def sequence(self) -> str | None:
            parts = self.path.strip("/").split("/")
            return parts[1] if len(parts) == 2 and parts[0] == fake.topic else None

        # Read the request body (empty when there is none). Every handler reads it
        # before answering: a socket closed with unread data sends a reset, which on
        # Windows can throw away the answer before the client reads it (httpx.ReadError,
        # WinError 10053). Real ntfy (Go's net/http) reads leftover body before closing.
        def body(self) -> bytes:
            return self.rfile.read(int(self.headers.get("Content-Length", 0)))

        # Send a status with a small JSON body.
        def answer(self, status: int, sequence: str | None) -> None:
            body = json.dumps({"sequence_id": sequence}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        # Publish a scheduled message.
        def do_POST(self) -> None:
            sequence = self.sequence()
            message = self.body().decode("utf-8")
            if sequence is None or "At" not in self.headers:
                self.answer(404 if sequence is None else 400, sequence)
                return
            self.answer(fake.publish(sequence, self.headers["At"], self.headers.get("Title", ""),
                                     self.headers.get("Tags", ""), message), sequence)

        # Cancel a scheduled message (a body, if any, is read and ignored).
        def do_DELETE(self) -> None:
            self.body()
            sequence = self.sequence()
            self.answer(404 if sequence is None else fake.cancel(sequence), sequence)

        # No request log lines on the console.
        def log_message(self, *args) -> None:
            pass

    return Handler

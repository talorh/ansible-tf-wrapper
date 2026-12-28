"""A stand-in for Cloudflare's API, with only what the dns stack's records need.

The real Cloudflare provider talks to it through CLOUDFLARE_BASE_URL, so a test runs the whole path with no account.
It models three things Cloudflare does: it gives a new record an ID, it refuses a record identical to one it has, and
it refuses a record it finds invalid. Here that is any record whose name starts with `refused.`.
"""

from __future__ import annotations

import json
import re
import threading
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

RECORDS = re.compile(r"^/zones/(?P<zone>[0-9a-f]{32})/dns_records(?:/(?P<id>[0-9a-f]{32}))?$")
MAX_BODY = 1_000_000
DRY_RUN = "dry_run=true"


@dataclass
class Account:
    """What the stand-in holds, and what it was asked."""

    url: str = ""
    records: dict[str, dict[str, Any]] = field(default_factory=dict)
    requests: list[tuple[str, str, str]] = field(default_factory=list)
    tokens: set[str] = field(default_factory=set)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def created(self) -> list[str]:
        """Names of the records it holds, in order."""
        return sorted(record["name"] for record in self.records.values())

    def writes(self) -> int:
        """Requests that would change something. A dry run asks Cloudflare to check a change without making it."""
        return sum(1 for method, _, query in self.requests if method != "GET" and query != DRY_RUN)

    def dry_runs(self) -> set[str]:
        """The last part of each path that was sent a dry run."""
        return {path.rsplit("/", 1)[-1] for _, path, query in self.requests if query == DRY_RUN}


def envelope(result: Any, errors: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {"success": not errors, "errors": errors or [], "messages": [], "result": result}


def handler(account: Account) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            """Keep the test output quiet."""

        def reply(self, status: int, body: dict[str, Any]) -> None:
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def refuse(self, status: int, code: int, message: str) -> None:
            self.reply(status, envelope(None, [{"code": code, "message": message}]))

        def begin(self) -> re.Match[str] | None:
            path, _, query = self.path.partition("?")
            with account.lock:
                account.requests.append((self.command, path, query))
                account.tokens.add(self.headers.get("Authorization", ""))
            found = RECORDS.match(path)
            if not found:
                self.refuse(404, 7003, "The stand-in has no such route.")
            return found

        def do_GET(self) -> None:
            found = self.begin()
            if not found:
                return
            with account.lock:
                record = account.records.get(found["id"] or "")
            if record is None:
                self.refuse(404, 81044, "Record does not exist.")
            else:
                self.reply(200, envelope(record))

        def do_POST(self) -> None:
            found = self.begin()
            if not found:
                return
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                self.refuse(413, 1000, "The body is too large.")
                return
            body = json.loads(self.rfile.read(length) or b"{}")
            identity = (body.get("name"), body.get("type"), body.get("content"), json.dumps(body.get("data")))
            if str(body.get("name", "")).startswith("refused."):
                self.refuse(400, 9005, "The stand-in refuses this record.")
                return
            with account.lock:
                same = [r for r in account.records.values() if r["identity"] == list(identity)]
                if same:
                    self.refuse(400, 81058, "An identical record already exists.")
                    return
                record_id = uuid.uuid4().hex
                account.records[record_id] = {
                    **body, "id": record_id, "identity": list(identity), "proxiable": True, "meta": {}, "settings": {},
                    "tags": [], "created_on": "2026-01-01T00:00:00Z", "modified_on": "2026-01-01T00:00:00Z",
                }  # fmt: skip
                record = account.records[record_id]
            self.reply(200, envelope(record))

    return Handler


@contextmanager
def running() -> Iterator[Account]:
    """Serve the stand-in on a free local port for as long as the block runs."""
    account = Account()
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler(account))
    account.url = f"http://127.0.0.1:{server.server_address[1]}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield account
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=10)

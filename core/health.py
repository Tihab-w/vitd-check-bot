"""Tiny HTTP endpoint so hosts that expect a web service (e.g. Render) see an open
port, and an uptime monitor has something to ping. Uses only the standard library."""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class _Handler(BaseHTTPRequestHandler):
    def _respond(self, with_body: bool) -> None:
        payload = b"ok"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if with_body:
            self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802 (http.server naming)
        self._respond(True)

    def do_HEAD(self) -> None:  # noqa: N802
        self._respond(False)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        """Stay quiet: pings arrive every few minutes."""


def start_health_server(port: int, host: str = "0.0.0.0") -> ThreadingHTTPServer:
    """Start the endpoint in a background (daemon) thread and return the server."""
    server = ThreadingHTTPServer((host, port), _Handler)
    threading.Thread(target=server.serve_forever, name="health", daemon=True).start()
    return server

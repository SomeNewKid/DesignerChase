"""Local HTTP server helpers for reviewing the generated website."""

from __future__ import annotations

import functools
import socket
import threading
from contextlib import AbstractContextManager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import TracebackType

from .paths import WEBSITE_ROOT

HOST = "127.0.0.1"
DEFAULT_PORT = 8000


class QuietStaticHandler(SimpleHTTPRequestHandler):
    """Serve static website files without per-request console noise."""

    def log_message(self, format: str, *args: object) -> None:
        """Suppress the default request logging."""


class WebsiteServer(AbstractContextManager["WebsiteServer"]):
    """Run a temporary local HTTP server for the generated website."""

    def __init__(self, website_root: Path = WEBSITE_ROOT) -> None:
        self.website_root = website_root
        self.port = find_available_port(DEFAULT_PORT)
        self.url = f"http://localhost:{self.port}/"
        self._server = create_server(website_root, HOST, self.port)
        self._thread = threading.Thread(target=self._server.serve_forever)

    def __enter__(self) -> WebsiteServer:
        self._thread.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


def create_server(
    website_root: Path,
    host: str,
    port: int,
) -> ThreadingHTTPServer:
    """Create a static-file HTTP server."""
    handler = functools.partial(QuietStaticHandler, directory=str(website_root))
    return ThreadingHTTPServer((host, port), handler)


def find_available_port(start_port: int) -> int:
    """Find the first available local port at or after the requested port."""
    port = start_port
    while not _port_is_available(HOST, port):
        port += 1

    return port


def _port_is_available(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((host, port))
        except OSError:
            return False

    return True

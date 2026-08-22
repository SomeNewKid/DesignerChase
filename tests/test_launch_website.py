"""Tests for the local website launcher."""

from __future__ import annotations

import http.client
import threading

from designer_chase.server import create_server, find_available_port


def test_website_server_serves_index_and_root_relative_files(tmp_path) -> None:
    """Verify root-relative website assets resolve from the website directory."""
    website_root = tmp_path
    (website_root / "index.htm").write_text(
        '<!doctype html><img src="/inventor.png" alt="Inventor">',
        encoding="utf-8",
    )
    (website_root / "inventor.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
    port = find_available_port(8100)
    server = create_server(website_root, "127.0.0.1", port)
    thread = threading.Thread(target=server.serve_forever)

    thread.start()
    try:
        index_response = _request(port, "/")
        image_response = _request(port, "/inventor.png")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    assert index_response.status == 200
    assert b"<img" in index_response.body
    assert image_response.status == 200
    assert image_response.body.startswith(b"\x89PNG")


class _Response:
    def __init__(self, status: int, body: bytes) -> None:
        self.status = status
        self.body = body


def _request(port: int, path: str) -> _Response:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        body = response.read()
    finally:
        connection.close()

    return _Response(response.status, body)

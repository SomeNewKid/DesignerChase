"""Launch a local HTTP server for the static website."""

from __future__ import annotations

import sys
import webbrowser

from designer_chase.paths import WEBSITE_ROOT
from designer_chase.server import DEFAULT_PORT, create_server, find_available_port


def main() -> int:
    """Start the website server and open it in the default browser."""
    if not WEBSITE_ROOT.is_dir():
        print(f"Website directory not found: {WEBSITE_ROOT}", file=sys.stderr)
        return 1

    port = find_available_port(DEFAULT_PORT)
    server = create_server(WEBSITE_ROOT, "127.0.0.1", port)
    url = f"http://localhost:{port}/"

    print(f"Serving {WEBSITE_ROOT}")
    print(f"Open {url}")
    webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping website server.")
    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

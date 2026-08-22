"""Framework-neutral Playwright tool implementations."""

from __future__ import annotations

import base64
import time
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import ConsoleMessage, Error, Page, sync_playwright

from .debug import print_tool_call
from .paths import SCREENSHOT_ROOT
from .server import WebsiteServer

DEFAULT_VIEWPORT_HEIGHT = 900


def render_page_screenshot(
    path: str = "/",
    viewport_width: int = 1280,
) -> list[dict[str, str]]:
    """Render a generated website page and return a screenshot to inspect."""
    print_tool_call(
        "render_page_screenshot",
        path=path,
        viewport_width=viewport_width,
    )
    screenshot_path = _screenshot_path(path)

    with WebsiteServer() as server:
        url = urljoin(server.url, path.lstrip("/"))
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(
                viewport={
                    "width": viewport_width,
                    "height": DEFAULT_VIEWPORT_HEIGHT,
                },
            )
            page.goto(url, wait_until="networkidle")
            page.screenshot(path=screenshot_path, full_page=True)
            browser.close()

    image_url = _image_data_url(screenshot_path)
    message = f"Rendered {url} and saved screenshot to {screenshot_path}."
    return [
        {"type": "text", "text": message},
        {"type": "image_url", "image_url": image_url, "detail": "high"},
    ]


def read_console_errors(path: str = "/") -> str:
    """Open a generated website page and report browser console/page errors."""
    print_tool_call("read_console_errors", path=path)
    messages: list[str] = []

    with WebsiteServer() as server:
        url = urljoin(server.url, path.lstrip("/"))
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            _capture_browser_errors(page, messages)
            response = page.goto(url, wait_until="networkidle")
            status = response.status if response is not None else "no response"
            browser.close()

    if not messages:
        return (
            f"No console errors or page errors found for {url}. HTTP status: {status}."
        )

    message_lines = [f"{url} returned HTTP status: {status}.", *messages]
    return "\n".join(message_lines)


def _capture_browser_errors(page: Page, messages: list[str]) -> None:
    page.on("console", lambda message: _record_console_message(message, messages))
    page.on("pageerror", lambda error: _record_page_error(error, messages))


def _record_console_message(message: ConsoleMessage, messages: list[str]) -> None:
    if message.type in {"error", "warning"}:
        messages.append(f"Console {message.type}: {message.text}")


def _record_page_error(error: Error, messages: list[str]) -> None:
    messages.append(f"Page error: {error.message}")


def _screenshot_path(path: str) -> Path:
    SCREENSHOT_ROOT.mkdir(parents=True, exist_ok=True)
    slug = path.strip("/").replace("/", "-") or "home"
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    return SCREENSHOT_ROOT / f"{timestamp}-{slug}.png"


def _image_data_url(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"

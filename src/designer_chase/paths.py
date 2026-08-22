"""Project paths used by Designer Chase."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESOURCES_ROOT = PROJECT_ROOT / "resources"
WEBSITE_ROOT = PROJECT_ROOT / ".website"
SCREENSHOT_ROOT = PROJECT_ROOT / ".screenshots"

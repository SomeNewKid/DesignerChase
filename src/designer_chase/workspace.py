"""Safe file operations for the generated website workspace."""

from __future__ import annotations

import base64
import json
import shutil
from pathlib import Path, PureWindowsPath

from .paths import RESOURCES_ROOT, SCREENSHOT_ROOT, WEBSITE_ROOT

TEXT_EXTENSIONS = {
    ".css",
    ".htm",
    ".html",
    ".js",
    ".json",
    ".md",
    ".txt",
}

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def clear_website_directory(website_root: Path = WEBSITE_ROOT) -> None:
    """Remove all generated website files from the website directory."""
    root = website_root.resolve()
    _ensure_directory_is_safe_to_clear(root)
    _clear_directory(root)


def clear_screenshot_directory(screenshot_root: Path = SCREENSHOT_ROOT) -> None:
    """Remove all generated screenshots from the screenshot directory."""
    root = screenshot_root.resolve()
    if root != SCREENSHOT_ROOT.resolve():
        raise ValueError(f"Refusing to clear unexpected directory: {root}")

    _clear_directory(root)


def _clear_directory(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for child in root.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def list_resource_files(resources_root: Path = RESOURCES_ROOT) -> str:
    """List files available in the resources directory."""
    root = resources_root.resolve()
    files = sorted(path for path in root.rglob("*") if path.is_file())
    return "\n".join(path.relative_to(root).as_posix() for path in files)


def read_resource_text(
    relative_path: str,
    resources_root: Path = RESOURCES_ROOT,
) -> str:
    """Read a text resource file."""
    path = _resolve_child(resources_root, relative_path)
    if path.suffix.lower() not in TEXT_EXTENSIONS:
        raise ValueError(f"Resource is not a supported text file: {relative_path}")

    return path.read_text(encoding="utf-8")


def read_source_materials(resources_root: Path = RESOURCES_ROOT) -> str:
    """Read all text resources needed to generate the website."""
    root = resources_root.resolve()
    source_paths = sorted(
        path
        for path in root.iterdir()
        if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS
    )
    sections = []

    for path in source_paths:
        relative_path = path.relative_to(root).as_posix()
        content = path.read_text(encoding="utf-8")
        sections.append(f"--- {relative_path} ---\n{content}")

    return "\n\n".join(sections)


def write_website_text(
    relative_path: str,
    content: str,
    website_root: Path = WEBSITE_ROOT,
) -> str:
    """Write a UTF-8 text file inside the website directory."""
    path = _resolve_child(website_root, relative_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return path.relative_to(website_root.resolve()).as_posix()


def read_website_text(
    relative_path: str,
    website_root: Path = WEBSITE_ROOT,
) -> str:
    """Read a UTF-8 text file inside the website directory."""
    path = _resolve_child(website_root, relative_path)
    if path.suffix.lower() not in TEXT_EXTENSIONS:
        raise ValueError(f"Website file is not a supported text file: {relative_path}")

    return path.read_text(encoding="utf-8")


def write_website_files(
    files_json: str,
    website_root: Path = WEBSITE_ROOT,
) -> str:
    """Write multiple UTF-8 text files inside the website directory."""
    parsed_files = json.loads(files_json)
    if not isinstance(parsed_files, dict):
        raise ValueError("Expected a JSON object mapping paths to text content.")

    written_paths = []
    for relative_path, content in parsed_files.items():
        if not isinstance(relative_path, str) or not isinstance(content, str):
            raise ValueError("Expected every JSON object key and value to be text.")

        written_path = write_website_text(relative_path, content, website_root)
        written_paths.append(written_path)

    return "\n".join(sorted(written_paths))


def write_website_binary(
    relative_path: str,
    base64_content: str,
    website_root: Path = WEBSITE_ROOT,
) -> str:
    """Write a base64-encoded binary file inside the website directory."""
    path = _resolve_child(website_root, relative_path)
    content = base64.b64decode(base64_content, validate=True)
    if path.suffix.lower() == ".png" and not content.startswith(PNG_SIGNATURE):
        raise ValueError(f"Generated file is not valid PNG data: {relative_path}")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path.relative_to(website_root.resolve()).as_posix()


def copy_resource_to_website(
    resource_relative_path: str,
    website_relative_path: str,
    resources_root: Path = RESOURCES_ROOT,
    website_root: Path = WEBSITE_ROOT,
) -> str:
    """Copy a resource file into the website directory."""
    source = _resolve_child(resources_root, resource_relative_path)
    destination = _resolve_child(website_root, website_relative_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return destination.relative_to(website_root.resolve()).as_posix()


def copy_standard_assets(
    resources_root: Path = RESOURCES_ROOT,
    website_root: Path = WEBSITE_ROOT,
) -> str:
    """Copy baseline scripts, baseline styles, and JPG images into website assets."""
    copied_paths = [
        copy_resource_to_website(
            "baseline.css",
            "-/styles/baseline.css",
            resources_root,
            website_root,
        ),
        copy_resource_to_website(
            "baseline.js",
            "-/scripts/baseline.js",
            resources_root,
            website_root,
        ),
    ]

    root = resources_root.resolve()
    for image_path in sorted(root.glob("*.jpg")):
        copied_path = copy_resource_to_website(
            image_path.name,
            f"-/images/{image_path.name}",
            resources_root,
            website_root,
        )
        copied_paths.append(copied_path)

    return "\n".join(copied_paths)


def list_website_files(website_root: Path = WEBSITE_ROOT) -> str:
    """List generated website files."""
    root = website_root.resolve()
    if not root.exists():
        return ""

    files = sorted(path for path in root.rglob("*") if path.is_file())
    return "\n".join(path.relative_to(root).as_posix() for path in files)


def _resolve_child(root: Path, relative_path: str) -> Path:
    normalized_path = _normalize_relative_path(relative_path)
    if Path(normalized_path).is_absolute():
        raise ValueError(f"Expected a relative path: {relative_path}")

    resolved_root = root.resolve()
    resolved_path = (resolved_root / normalized_path).resolve()
    if resolved_path != resolved_root and resolved_root not in resolved_path.parents:
        raise ValueError(f"Path escapes the allowed directory: {relative_path}")

    return resolved_path


def _normalize_relative_path(relative_path: str) -> str:
    if not relative_path:
        raise ValueError(f"Expected a relative path: {relative_path}")

    normalized_path = relative_path.strip().replace("\\", "/")
    windows_path = PureWindowsPath(normalized_path)
    if windows_path.drive or normalized_path.startswith("//"):
        raise ValueError(f"Expected a relative path: {relative_path}")

    normalized_path = normalized_path.lstrip("/")
    if not normalized_path:
        raise ValueError(f"Expected a relative path: {relative_path}")

    return normalized_path


def _ensure_directory_is_safe_to_clear(path: Path) -> None:
    expected = WEBSITE_ROOT.resolve()
    if path != expected:
        raise ValueError(f"Refusing to clear unexpected directory: {path}")

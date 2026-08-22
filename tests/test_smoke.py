"""Smoke tests for Designer Chase."""

import base64
from dataclasses import dataclass

from designer_chase import workspace
from designer_chase.agent import (
    ALLOW_BATCH_TOOLS,
    INSTRUCTIONS,
    _tool_list,
    _turn_count,
)


@dataclass
class _FakeRunResult:
    _current_turn: int


def test_test_suite_is_configured() -> None:
    """Verify pytest can collect and run project tests."""
    assert True


def test_write_website_text_stays_inside_directory(tmp_path) -> None:
    """Verify generated website writes are limited to the website root."""
    written_path = workspace.write_website_text("index.htm", "Hello", tmp_path)

    assert written_path == "index.htm"
    assert (tmp_path / "index.htm").read_text(encoding="utf-8") == "Hello"


def test_write_website_text_accepts_root_relative_path(tmp_path) -> None:
    """Verify generated website writes accept browser-style root paths."""
    written_path = workspace.write_website_text(
        "/-/styles/baseline.css",
        "body {}",
        tmp_path,
    )

    assert written_path == "-/styles/baseline.css"
    assert (tmp_path / "-/styles/baseline.css").read_text(encoding="utf-8") == "body {}"


def test_write_website_text_rejects_parent_escape(tmp_path) -> None:
    """Verify generated website writes cannot escape the website root."""
    try:
        workspace.write_website_text("../outside.htm", "Hello", tmp_path)
    except ValueError as error:
        assert "escapes" in str(error)
    else:
        raise AssertionError("Expected ValueError for path traversal.")


def test_write_website_text_rejects_drive_path(tmp_path) -> None:
    """Verify generated website writes reject Windows absolute paths."""
    try:
        workspace.write_website_text("C:/outside.htm", "Hello", tmp_path)
    except ValueError as error:
        assert "relative path" in str(error)
    else:
        raise AssertionError("Expected ValueError for absolute drive path.")


def test_read_website_text_reads_generated_file(tmp_path) -> None:
    """Verify generated website text files can be read back."""
    (tmp_path / "index.htm").write_text("Hello", encoding="utf-8")

    content = workspace.read_website_text("index.htm", tmp_path)

    assert content == "Hello"


def test_read_website_text_rejects_parent_escape(tmp_path) -> None:
    """Verify generated website reads cannot escape the website root."""
    try:
        workspace.read_website_text("../outside.htm", tmp_path)
    except ValueError as error:
        assert "escapes" in str(error)
    else:
        raise AssertionError("Expected ValueError for path traversal.")


def test_write_website_files_writes_multiple_files(tmp_path) -> None:
    """Verify multiple generated website files can be written in one call."""
    written_paths = workspace.write_website_files(
        '{"index.htm": "Home", "-/styles/website.css": "body {}"}',
        tmp_path,
    )

    assert "-/styles/website.css" in written_paths
    assert "index.htm" in written_paths
    assert (tmp_path / "index.htm").read_text(encoding="utf-8") == "Home"


def test_turn_count_uses_sdk_private_turn_when_needed() -> None:
    """Verify the runner can report turns from non-streaming SDK results."""
    assert _turn_count(_FakeRunResult(_current_turn=17)) == 17


def test_batch_tools_are_hidden_when_disabled() -> None:
    """Verify batch tools are not exposed when the batch flag is disabled."""
    assert ALLOW_BATCH_TOOLS is False

    tool_names = {getattr(tool, "name", "") for tool in _tool_list()}

    assert "read_source_materials" not in tool_names
    assert "write_website_files" not in tool_names
    assert "copy_standard_assets" not in tool_names


def test_batch_instructions_are_hidden_when_disabled() -> None:
    """Verify instructions do not encourage unavailable batch tools."""
    assert "read_source_materials" not in INSTRUCTIONS
    assert "write_website_files" not in INSTRUCTIONS
    assert "copy_standard_assets" not in INSTRUCTIONS


def test_write_website_binary_writes_png(tmp_path) -> None:
    """Verify generated PNG assets can be written from base64 content."""
    png_bytes = workspace.PNG_SIGNATURE + b"\x00\x00\x00\rIHDR"
    encoded = base64.b64encode(png_bytes).decode("ascii")

    written_path = workspace.write_website_binary(
        "-/images/generated.png", encoded, tmp_path
    )

    assert written_path == "-/images/generated.png"
    assert (tmp_path / "-/images/generated.png").read_bytes() == png_bytes


def test_write_website_binary_rejects_invalid_png(tmp_path) -> None:
    """Verify .png outputs must contain PNG data."""
    encoded = base64.b64encode(b"not a png").decode("ascii")

    try:
        workspace.write_website_binary("-/images/generated.png", encoded, tmp_path)
    except ValueError as error:
        assert "not valid PNG" in str(error)
    else:
        raise AssertionError("Expected ValueError for invalid PNG data.")

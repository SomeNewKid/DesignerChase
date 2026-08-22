"""Debug output helpers for agent tool calls."""

from __future__ import annotations

import json

MAX_SHORT_STRING_LENGTH = 120


def print_tool_call(tool_name: str, **arguments: object) -> None:
    """Print a concise terminal trace for a tool call."""
    argument_text = ", ".join(
        f"{name}={_summarize_argument(name, value)}"
        for name, value in arguments.items()
    )
    print(f"{tool_name}({argument_text})", flush=True)


def _summarize_argument(name: str, value: object) -> str:
    if not isinstance(value, str):
        return repr(value)

    if name == "base64_content":
        return f"<base64 length={len(value)}>"

    if name == "files_json":
        return _summarize_files_json(value)

    if len(value) <= MAX_SHORT_STRING_LENGTH and "\n" not in value:
        return repr(value)

    return f"<text length={len(value)}>"


def _summarize_files_json(value: str) -> str:
    try:
        parsed_value = json.loads(value)
    except json.JSONDecodeError:
        return f"<json length={len(value)} invalid>"

    if not isinstance(parsed_value, dict):
        return f"<json length={len(value)} type={type(parsed_value).__name__}>"

    keys = [key for key in parsed_value if isinstance(key, str)]
    preview = ", ".join(keys[:5])
    if len(keys) > 5:
        preview = f"{preview}, ..."

    return f"<json length={len(value)} files={len(keys)} paths=[{preview}]>"

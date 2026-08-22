"""Framework-neutral file tool implementations."""

from __future__ import annotations

from . import workspace
from .debug import print_tool_call


def list_resource_files() -> str:
    """List files available in the resources directory."""
    print_tool_call("list_resource_files")
    return workspace.list_resource_files()


def read_resource_file(relative_path: str) -> str:
    """Read a text file from the resources directory."""
    print_tool_call("read_resource_file", relative_path=relative_path)
    return workspace.read_resource_text(relative_path)


def read_source_materials() -> str:
    """Read all text source materials needed to generate the website."""
    print_tool_call("read_source_materials")
    return workspace.read_source_materials()


def write_website_file(relative_path: str, content: str) -> str:
    """Write a text file into the generated website directory."""
    print_tool_call(
        "write_website_file",
        relative_path=relative_path,
        content=content,
    )
    written_path = workspace.write_website_text(relative_path, content)
    return f"Wrote {written_path}."


def read_website_file(relative_path: str) -> str:
    """Read a text file from the generated website directory."""
    print_tool_call("read_website_file", relative_path=relative_path)
    return workspace.read_website_text(relative_path)


def write_website_files(files_json: str) -> str:
    """Write multiple website text files from a JSON object of path to content."""
    print_tool_call("write_website_files", files_json=files_json)
    written_paths = workspace.write_website_files(files_json)
    return f"Wrote these files:\n{written_paths}"


def write_website_binary_file(relative_path: str, base64_content: str) -> str:
    """Write a base64-encoded binary file into the generated website directory."""
    print_tool_call(
        "write_website_binary_file",
        relative_path=relative_path,
        base64_content=base64_content,
    )
    written_path = workspace.write_website_binary(relative_path, base64_content)
    return f"Wrote binary file {written_path}."


def copy_resource_file(
    resource_relative_path: str,
    website_relative_path: str,
) -> str:
    """Copy a file from resources into the generated website directory."""
    print_tool_call(
        "copy_resource_file",
        resource_relative_path=resource_relative_path,
        website_relative_path=website_relative_path,
    )
    copied_path = workspace.copy_resource_to_website(
        resource_relative_path,
        website_relative_path,
    )
    return f"Copied {resource_relative_path} to {copied_path}."


def copy_standard_assets() -> str:
    """Copy baseline CSS/JS and all JPG images into generated asset folders."""
    print_tool_call("copy_standard_assets")
    copied_paths = workspace.copy_standard_assets()
    return f"Copied these assets:\n{copied_paths}"


def list_website_files() -> str:
    """List files that have been generated in the website directory."""
    print_tool_call("list_website_files")
    return workspace.list_website_files()

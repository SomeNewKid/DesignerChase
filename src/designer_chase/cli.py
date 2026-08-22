"""Command-line interface for Designer Chase."""

from __future__ import annotations

from .agent import run


def main(argv: list[str] | None = None) -> int:
    """Run the website-generation agent."""
    _ = argv
    final_output = run()
    print(final_output)
    return 0

"""Validate a pull request title as a Conventional Commit."""

from __future__ import annotations

import argparse
import re

_HEADER = re.compile(
    r"^[a-z][a-z0-9-]*"
    r"(?:\([^)\r\n]+\))?"
    r"!?: [^\s].*$"
)


def main() -> None:
    """Check the provided pull request title."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title", help="Conventional Commit title to validate")
    args = parser.parse_args()
    if _HEADER.fullmatch(args.title) is None:
        parser.error(
            "title must follow Conventional Commits, for example "
            "'feat: add a journey option' or 'fix!: migrate stored config'"
        )


if __name__ == "__main__":
    main()

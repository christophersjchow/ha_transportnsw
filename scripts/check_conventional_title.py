"""Validate a pull request title as a Conventional Commit."""

from __future__ import annotations

import argparse

from prepare_release import parse_conventional_header


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title", help="Conventional Commit title to validate")
    args = parser.parse_args()
    if parse_conventional_header(args.title) is None:
        parser.error(
            "title must follow Conventional Commits, for example "
            "'feat: add a journey option' or 'fix!: migrate stored config'"
        )


if __name__ == "__main__":
    main()

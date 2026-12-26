"""Validate a version tag and extract its changelog section for a GitHub release."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

_VERSION_TAG = re.compile(r"v(?P<version>\d+\.\d+\.\d+)")


def extract_release_notes(
    tag: str, manifest_path: Path, changelog_path: Path
) -> tuple[str, str]:
    """Return the release version and notes after validating repository metadata."""
    match = _VERSION_TAG.fullmatch(tag)
    if match is None:
        raise ValueError(f"Expected a version tag like v3.4.0, got {tag!r}")

    version = match.group("version")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_version = manifest.get("version")
    if manifest_version != version:
        raise ValueError(
            f"Tag version {version} does not match manifest version {manifest_version}"
        )

    lines = changelog_path.read_text(encoding="utf-8").splitlines()
    heading = f"## {version}"
    try:
        start = lines.index(heading) + 1
    except ValueError as err:
        raise ValueError(f"CHANGELOG.md is missing {heading!r}") from err

    end = next(
        (index for index in range(start, len(lines)) if lines[index].startswith("## ")),
        len(lines),
    )
    notes = "\n".join(lines[start:end]).strip()
    if not notes:
        raise ValueError(f"CHANGELOG.md has no notes below {heading!r}")

    return version, notes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Version tag, for example v3.4.0")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("custom_components/transportnsw_departures/manifest.json"),
    )
    parser.add_argument("--changelog", type=Path, default=Path("CHANGELOG.md"))
    parser.add_argument("--output", type=Path, default=Path("release-notes.md"))
    args = parser.parse_args()

    try:
        _, notes = extract_release_notes(args.tag, args.manifest, args.changelog)
    except (OSError, json.JSONDecodeError, ValueError) as err:
        parser.error(str(err))

    args.output.write_text(f"{notes}\n", encoding="utf-8")


if __name__ == "__main__":
    main()

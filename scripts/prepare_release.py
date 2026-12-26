"""Generate release notes from Conventional Commits."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Iterable

_VERSION_TAG = re.compile(r"v(?P<version>\d+\.\d+\.\d+)")
_HEADER = re.compile(
    r"^(?P<type>[a-z][a-z0-9-]*)"
    r"(?:\((?P<scope>[^()\r\n]+)\))?"
    r"(?P<breaking>!)?: (?P<description>\S.*)$"
)
_BREAKING_FOOTER = re.compile(r"^BREAKING(?: CHANGE|-CHANGE):\s*(.*)$")
_ANY_FOOTER = re.compile(r"^[A-Za-z][A-Za-z0-9-]*(?: [A-Za-z][A-Za-z0-9-]*)?:\s")
_COMMIT_URL = "https://github.com/christophersjchow/ha-transportnsw-departures/commit"
_SECTION_ORDER = (
    "Breaking Changes",
    "Features",
    "Bug Fixes",
    "Performance",
    "Maintenance",
    "Reverts",
)
_SECTION_BY_TYPE = {
    "feat": "Features",
    "fix": "Bug Fixes",
    "perf": "Performance",
    "refactor": "Maintenance",
    "revert": "Reverts",
}


@dataclass(frozen=True)
class ConventionalHeader:
    """Parsed Conventional Commit header."""

    commit_type: str
    scope: str | None
    description: str
    breaking: bool


def parse_conventional_header(subject: str) -> ConventionalHeader | None:
    """Parse a Conventional Commit subject, returning None for other subjects."""
    match = _HEADER.fullmatch(subject)
    if match is None:
        return None
    return ConventionalHeader(
        commit_type=match.group("type"),
        scope=match.group("scope"),
        description=match.group("description"),
        breaking=match.group("breaking") is not None,
    )


def _breaking_footer(body: str) -> str | None:
    lines = body.splitlines()
    for index, line in enumerate(lines):
        match = _BREAKING_FOOTER.match(line)
        if match is None:
            continue
        description = [match.group(1).strip()] if match.group(1).strip() else []
        for continuation in lines[index + 1 :]:
            if not continuation.strip() or _ANY_FOOTER.match(continuation):
                break
            description.append(continuation.strip())
        return " ".join(description).strip()
    return None


def render_release_notes(commits: Iterable[tuple[str, str, str]]) -> str:
    """Render selected conventional commits as categorized Markdown notes."""
    grouped: dict[str, list[str]] = {section: [] for section in _SECTION_ORDER}
    for sha, subject, body in commits:
        header = parse_conventional_header(subject)
        if header is None:
            continue

        breaking_description = _breaking_footer(body)
        if header.breaking or breaking_description:
            section = "Breaking Changes"
            description = breaking_description or header.description
        else:
            section = _SECTION_BY_TYPE.get(header.commit_type)
            if section is None:
                continue
            description = header.description

        scope = f"**{header.scope}:** " if header.scope else ""
        commit_link = f"[{sha[:7]}]({_COMMIT_URL}/{sha})"
        grouped[section].append(f"- {scope}{description} ({commit_link})")

    rendered = []
    for section in _SECTION_ORDER:
        if not grouped[section]:
            continue
        rendered.extend((f"## {section}", "", *grouped[section], ""))

    if not rendered:
        return "No user-facing Conventional Commits were found for this release."
    return "\n".join(rendered).strip()


def _validate_tag(tag: str, manifest_path: Path) -> str:
    match = _VERSION_TAG.fullmatch(tag)
    if match is None:
        raise ValueError(f"Expected a version tag like v4.0.0, got {tag!r}")

    version = match.group("version")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_version = manifest.get("version")
    if manifest_version != version:
        raise ValueError(
            f"Tag version {version} does not match manifest version {manifest_version}"
        )
    return version


def extract_release_notes(
    tag: str, manifest_path: Path, changelog_path: Path
) -> tuple[str, str]:
    """Extract notes from a legacy manually maintained changelog section."""
    version = _validate_tag(tag, manifest_path)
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


def _git_output(*args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ValueError(result.stderr.strip() or "Unable to read git history")
    return result.stdout.strip()


def _revision_for_tag(tag: str, baseline_path: Path) -> str:
    tag_ref = f"refs/tags/{tag}^{{commit}}"
    result = subprocess.run(
        ["git", "rev-parse", "--verify", tag_ref],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ValueError(f"Tag {tag} is not available in this checkout")

    previous = subprocess.run(
        [
            "git",
            "describe",
            "--tags",
            "--abbrev=0",
            "--match",
            "v[0-9]*",
            f"{tag}^",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    if previous.returncode == 0 and previous.stdout.strip():
        return f"{previous.stdout.strip()}..{tag}"

    baseline = baseline_path.read_text(encoding="utf-8").strip()
    if not baseline:
        raise ValueError(f"{baseline_path} does not contain a release baseline")
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", baseline, tag],
        check=False,
        capture_output=True,
        text=True,
    )
    if ancestor.returncode != 0:
        raise ValueError(
            f"Release baseline {baseline!r} is not an ancestor of tag {tag}"
        )
    return f"{baseline}..{tag}"


def generate_release_notes(
    tag: str, manifest_path: Path, baseline_path: Path
) -> tuple[str, str]:
    """Build release notes from conventional commits since the previous tag."""
    version = _validate_tag(tag, manifest_path)
    revision = _revision_for_tag(tag, baseline_path)
    log_format = "%H%x1f%s%x1f%b%x1e"
    raw_log = _git_output("log", "--no-merges", f"--format={log_format}", revision)

    commits = []
    for record in raw_log.split("\x1e"):
        fields = record.strip("\n").split("\x1f", 2)
        if len(fields) == 3 and fields[0]:
            commits.append((fields[0], fields[1], fields[2]))

    return version, render_release_notes(commits)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Version tag, for example v4.0.0")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("custom_components/transportnsw_departures/manifest.json"),
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        default=Path("scripts/release-baseline.txt"),
    )
    parser.add_argument("--output", type=Path, default=Path("release-notes.md"))
    args = parser.parse_args()

    try:
        _, notes = generate_release_notes(args.tag, args.manifest, args.baseline)
    except (OSError, json.JSONDecodeError, ValueError) as err:
        parser.error(str(err))

    args.output.write_text(f"{notes}\n", encoding="utf-8")


if __name__ == "__main__":
    main()

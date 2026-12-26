"""Tests for release version and changelog validation."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from unittest import TestCase

from scripts.prepare_release import extract_release_notes


class ExtractReleaseNotesTest(TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.directory = Path(self.tempdir.name)
        self.manifest = self.directory / "manifest.json"
        self.changelog = self.directory / "CHANGELOG.md"
        self.manifest.write_text(json.dumps({"version": "3.4.0"}), encoding="utf-8")
        self.changelog.write_text(
            "# Changelog\n\n## 3.4.0\n\n- Add the change.\n\n## 3.3.0\n- Earlier change.\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_extracts_version_notes_and_ignores_older_sections(self) -> None:
        version, notes = extract_release_notes("v3.4.0", self.manifest, self.changelog)

        self.assertEqual(version, "3.4.0")
        self.assertEqual(notes, "- Add the change.")

    def test_rejects_non_semver_tags(self) -> None:
        with self.assertRaisesRegex(ValueError, "Expected a version tag"):
            extract_release_notes("release-3.4.0", self.manifest, self.changelog)

    def test_requires_tag_to_match_manifest(self) -> None:
        with self.assertRaisesRegex(ValueError, "does not match manifest"):
            extract_release_notes("v3.5.0", self.manifest, self.changelog)

    def test_requires_matching_changelog_heading(self) -> None:
        self.changelog.write_text("# Changelog\n", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "is missing"):
            extract_release_notes("v3.4.0", self.manifest, self.changelog)

    def test_rejects_empty_changelog_section(self) -> None:
        self.changelog.write_text(
            "# Changelog\n## 3.4.0\n\n## 3.3.0\n", encoding="utf-8"
        )

        with self.assertRaisesRegex(ValueError, "has no notes"):
            extract_release_notes("v3.4.0", self.manifest, self.changelog)

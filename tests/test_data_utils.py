"""Tests for the integration's pure journey-data helpers."""

from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest import TestCase

DATA_UTILS_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "ha_transportnsw"
    / "data_utils.py"
)
DATA_UTILS_SPEC = spec_from_file_location("transportnsw_data_utils", DATA_UTILS_PATH)
assert DATA_UTILS_SPEC is not None and DATA_UTILS_SPEC.loader is not None
DATA_UTILS_MODULE = module_from_spec(DATA_UTILS_SPEC)
DATA_UTILS_SPEC.loader.exec_module(DATA_UTILS_MODULE)
extract_from_hierarchy = DATA_UTILS_MODULE.extract_from_hierarchy
get_journey_data = DATA_UTILS_MODULE.get_journey_data


class GetJourneyDataTest(TestCase):
    """Verify safe lookup of a journey result for one subentry."""

    def test_returns_requested_journey(self) -> None:
        data = {"journey-a": [{"id": "first"}, {"id": "second"}]}

        self.assertEqual(get_journey_data(data, "journey-a", 1), {"id": "second"})

    def test_returns_none_when_coordinator_data_is_missing(self) -> None:
        self.assertIsNone(get_journey_data(None, "journey-a", 0))

    def test_returns_none_when_subentry_is_missing(self) -> None:
        self.assertIsNone(get_journey_data({}, "journey-a", 0))

    def test_returns_none_when_journey_index_is_out_of_range(self) -> None:
        self.assertIsNone(get_journey_data({"journey-a": []}, "journey-a", 0))

    def test_returns_none_for_negative_journey_index(self) -> None:
        self.assertIsNone(
            get_journey_data({"journey-a": [{"id": "first"}]}, "journey-a", -1)
        )


class ExtractFromHierarchyTest(TestCase):
    """Verify nested dictionary and list traversal with safe fallbacks."""

    def test_reads_nested_dict_and_list_values(self) -> None:
        value = {"journeys": [{"origin": {"name": "Epping"}}]}

        self.assertEqual(
            extract_from_hierarchy(value, "journeys.0.origin.name"), "Epping"
        )

    def test_accepts_a_custom_separator(self) -> None:
        self.assertEqual(
            extract_from_hierarchy({"journeys": [4]}, "journeys/0", "/"), 4
        )

    def test_returns_default_for_missing_root_or_path(self) -> None:
        self.assertEqual(
            extract_from_hierarchy(None, "value", default="missing"), "missing"
        )
        self.assertEqual(
            extract_from_hierarchy({}, None, default="missing"), "missing"
        )

    def test_returns_default_for_missing_dict_key(self) -> None:
        self.assertEqual(
            extract_from_hierarchy({}, "value", default="missing"), "missing"
        )

    def test_returns_default_for_invalid_list_index(self) -> None:
        self.assertEqual(
            extract_from_hierarchy(["value"], "bad", default="missing"), "missing"
        )
        self.assertEqual(
            extract_from_hierarchy(["value"], "1", default="missing"), "missing"
        )

    def test_returns_default_when_path_reaches_a_scalar(self) -> None:
        self.assertEqual(
            extract_from_hierarchy({"value": 7}, "value.child", default="missing"),
            "missing",
        )

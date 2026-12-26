"""Tests for optional sensor selection profiles."""

from __future__ import annotations

from unittest import TestCase

from component_module_loader import load_component_module

sensor_options = load_component_module("sensor_options")
get_optional_sensors = sensor_options.get_optional_sensors
set_optional_sensors = sensor_options.set_optional_sensors


class GetOptionalSensorsTest(TestCase):
    """Verify only the stored sensor option groups are selected."""

    def test_keeps_supported_groups_and_ignores_other_entry_data(self) -> None:
        data = {
            "time_and_change_sensors": {"changes": True},
            "origin_sensors": {"origin_name": False},
            "destination_sensors": {"destination_name": True},
            "device_trackers": {"first_leg_device_tracker": "always"},
            "unrelated_option": "ignored",
        }

        self.assertEqual(
            get_optional_sensors(data),
            {key: value for key, value in data.items() if key != "unrelated_option"},
        )

    def test_returns_empty_mapping_when_no_groups_are_present(self) -> None:
        self.assertEqual(get_optional_sensors({"other": True}), {})


class SetOptionalSensorsTest(TestCase):
    """Verify every supported profile and the unknown-value fallback."""

    def test_changes_and_times_profile(self) -> None:
        options = set_optional_sensors("changes_and_times")

        self.assertTrue(all(options["time_and_change_sensors"].values()))
        self.assertFalse(any(options["origin_sensors"].values()))
        self.assertFalse(any(options["destination_sensors"].values()))
        self.assertEqual(
            options["device_trackers"]["last_leg_device_tracker"],
            sensor_options.DEFAULT_FIRST_LEG_DEVICE_TRACKER,
        )

    def test_verbose_profile(self) -> None:
        options = set_optional_sensors("verbose")

        self.assertTrue(all(options["time_and_change_sensors"].values()))
        self.assertTrue(all(options["origin_sensors"].values()))
        self.assertTrue(all(options["destination_sensors"].values()))
        self.assertEqual(
            options["device_trackers"],
            {
                "first_leg_device_tracker": "always",
                "last_leg_device_tracker": "if_not_duplicated",
                "origin_device_tracker": "always",
                "destination_device_tracker": "always",
            },
        )

    def test_basic_profile(self) -> None:
        options = set_optional_sensors("basic")

        self.assertEqual(
            options["time_and_change_sensors"],
            {
                "changes": True,
                "delay": False,
                "departure_time": False,
                "arrival_time": True,
                "duration": False,
            },
        )
        self.assertFalse(any(options["origin_sensors"].values()))
        self.assertFalse(any(options["destination_sensors"].values()))

    def test_medium_profile(self) -> None:
        options = set_optional_sensors("medium")

        self.assertEqual(
            options["time_and_change_sensors"],
            {
                "changes": True,
                "delay": False,
                "departure_time": False,
                "arrival_time": True,
                "duration": True,
            },
        )
        self.assertEqual(options["origin_sensors"]["origin_name"], True)
        self.assertEqual(options["origin_sensors"]["origin_detail"], True)
        self.assertEqual(options["destination_sensors"]["destination_detail"], True)
        self.assertFalse(options["destination_sensors"]["destination_name"])

    def test_unknown_profile_disables_optional_sensors(self) -> None:
        options = set_optional_sensors("unknown")

        self.assertFalse(any(options["time_and_change_sensors"].values()))
        self.assertFalse(any(options["origin_sensors"].values()))
        self.assertFalse(any(options["destination_sensors"].values()))

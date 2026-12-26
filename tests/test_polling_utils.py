"""Tests for Home Assistant-independent polling calculations."""

from __future__ import annotations

from datetime import datetime, time
from unittest import TestCase

from component_module_loader import load_component_module

polling_utils = load_component_module("polling_utils")
calculate_auto_poll_interval = polling_utils.calculate_auto_poll_interval
evaluate_poll_window = polling_utils.evaluate_poll_window


class EvaluatePollWindowTest(TestCase):
    """Verify polling window boundaries and return values."""

    def test_before_window_returns_start_time(self) -> None:
        result = evaluate_poll_window("06:30:00", "22:00:00", time(6, 29), "23:59:59")

        self.assertEqual(result, (False, time(6, 30)))

    def test_window_boundaries_are_inclusive(self) -> None:
        for now in (time(6, 30), time(22, 0)):
            with self.subTest(now=now):
                result = evaluate_poll_window("06:30:00", "22:00:00", now, "23:59:59")

                self.assertEqual(result, (True, time(22, 0)))

    def test_after_window_returns_start_time(self) -> None:
        self.assertEqual(
            evaluate_poll_window("06:30:00", "22:00:00", time(22, 1), "23:59:59"),
            (False, time(6, 30)),
        )

    def test_default_end_time_has_no_next_boundary(self) -> None:
        self.assertEqual(
            evaluate_poll_window("00:00:00", "23:59:59", time(12), "23:59:59"),
            (True, None),
        )


class CalculateAutoPollIntervalTest(TestCase):
    """Verify quota, time remaining, and minimum interval calculations."""

    @staticmethod
    def calculate(
        *,
        daily_api_calls: int,
        rolling_average_api_calls: int | float,
        percent_available: float = 0.95,
        end_time: str = "22:00:00",
        now: datetime = datetime(2026, 1, 1, 12),
    ) -> int:
        return calculate_auto_poll_interval(
            daily_api_calls=daily_api_calls,
            rolling_average_api_calls=rolling_average_api_calls,
            percent_available=percent_available,
            end_time=end_time,
            now=now,
            api_daily_limit=60_000,
            min_auto_scan_interval=5,
        )

    def test_uses_minimum_interval_without_a_positive_average(self) -> None:
        self.assertEqual(
            self.calculate(daily_api_calls=0, rolling_average_api_calls=0), 5
        )

    def test_calculates_interval_from_remaining_quota_and_window(self) -> None:
        interval = self.calculate(
            daily_api_calls=0,
            rolling_average_api_calls=30,
            percent_available=0.5,
        )

        self.assertEqual(interval, 37)

    def test_clamps_interval_to_minimum(self) -> None:
        interval = self.calculate(
            daily_api_calls=0,
            rolling_average_api_calls=1,
            end_time="12:01:00",
            now=datetime(2026, 1, 1, 12),
        )

        self.assertEqual(interval, 5)

    def test_waits_until_poll_window_closes_when_no_polls_are_allocated(self) -> None:
        cases = (
            ("daily quota exhausted", {"daily_api_calls": 60_000}),
            ("positive remainder rounds down", {"daily_api_calls": 59_999}),
            ("zero allocation", {"daily_api_calls": 0, "percent_available": 0}),
        )

        for name, case in cases:
            with self.subTest(name=name):
                interval = self.calculate(
                    rolling_average_api_calls=3,
                    **case,
                )

                self.assertEqual(interval, 10 * 60 * 60 + 1)

    def test_uses_minimum_interval_when_poll_window_has_ended(self) -> None:
        interval = self.calculate(
            daily_api_calls=60_000,
            rolling_average_api_calls=3,
            end_time="11:00:00",
            now=datetime(2026, 1, 1, 12),
        )

        self.assertEqual(interval, 5)

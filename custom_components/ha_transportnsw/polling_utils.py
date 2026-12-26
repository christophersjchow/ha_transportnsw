"""Pure calculations for Transport NSW polling windows and API quotas."""

from __future__ import annotations

from datetime import datetime, time


def evaluate_poll_window(
    start_time_value: str,
    end_time_value: str,
    now: time,
    default_end_time_value: str,
) -> tuple[bool, time | None]:
    """Return whether polling is active and the next configured boundary."""
    start_time = time.fromisoformat(start_time_value)
    end_time = time.fromisoformat(end_time_value)

    if not start_time <= now <= end_time:
        return False, start_time

    if end_time == time.fromisoformat(default_end_time_value):
        return True, None

    return True, end_time


def calculate_auto_poll_interval(
    *,
    daily_api_calls: int,
    rolling_average_api_calls: int | float,
    percent_available: float,
    end_time: str,
    now: datetime,
    api_daily_limit: int,
    min_auto_scan_interval: int,
) -> int:
    """Calculate a quota-aware interval without depending on Home Assistant."""
    remaining_api_calls = api_daily_limit - daily_api_calls

    target_time = datetime.strptime(end_time, "%H:%M:%S").time()
    end_time_tz = datetime.combine(
        now.date(),
        target_time,
        tzinfo=now.tzinfo,
    )
    minutes_until_last_window = (end_time_tz - now).total_seconds() / 60

    if rolling_average_api_calls > 0:
        max_polls = int(
            (remaining_api_calls / rolling_average_api_calls) * percent_available
        )
        if max_polls > 0:
            min_refresh_rate_secs = (
                int((minutes_until_last_window / max_polls) * 60) + 1
            )
        else:
            # No more polls fit in the remaining allowance. Wait until the
            # configured window ends instead of immediately spending more quota.
            min_refresh_rate_secs = int(max(minutes_until_last_window, 0) * 60) + 1
    else:
        min_refresh_rate_secs = min_auto_scan_interval

    return (
        min_refresh_rate_secs
        if min_refresh_rate_secs > min_auto_scan_interval
        else min_auto_scan_interval
    )

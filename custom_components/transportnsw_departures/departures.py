"""Format Transport NSW journeys as a departures-card sensor payload."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

DEPARTURES_VERSION = 1

_TRANSPORT_MODE_MAP = {
    "bus": "bus",
    "coach": "bus",
    "ferry": "ferry",
    "light rail": "tram",
    "lightrail": "tram",
    "metro": "metro",
    "school bus": "bus",
    "train": "train",
    "walk": "other",
}


def _as_mapping(value: Any) -> Mapping[str, Any]:
    """Return a mapping value, or an empty mapping for malformed input."""
    return value if isinstance(value, Mapping) else {}


def _parse_timestamp(value: Any) -> tuple[str, datetime] | None:
    """Parse an ISO 8601 timestamp while preserving its original string."""
    if not isinstance(value, str) or not value:
        return None

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)

    return value, parsed


def _alert_notice(alerts: Any) -> str | None:
    """Turn raw Transport NSW journey alerts into a card notice string."""
    if not isinstance(alerts, list):
        return None

    notices: list[str] = []
    for raw_alert in alerts:
        alert = _as_mapping(raw_alert)
        properties = _as_mapping(alert.get("properties"))
        notice = properties.get("smsText") or properties.get("speechText")
        if isinstance(notice, str) and notice.strip() and notice not in notices:
            notices.append(notice.strip())

    return " · ".join(notices) or None


def _departure_id(
    journey: Mapping[str, Any],
    *,
    origin_stop_id: Any,
    line: str,
    headsign: str,
    scheduled: str,
) -> str:
    """Build a stable identifier for one service departure."""
    trip_id = journey.get("origin_gtfs_trip_id") or journey.get(
        "origin_real_time_trip_id"
    )
    if not isinstance(trip_id, (str, int)) or not str(trip_id):
        trip_id = (
            f"{origin_stop_id or 'unknown'}:{line or 'unknown'}:{headsign or 'unknown'}"
        )

    return f"tfnsw:{trip_id}:{scheduled}"


def build_departures_payload(
    journeys: Sequence[Any] | None,
    *,
    origin_name: str,
    destination_name: str,
    attribution: str,
    journey_display_name: str | None = None,
) -> tuple[str | None, dict[str, Any]]:
    """Return the next departure timestamp and version 1 card attributes.

    Each row represents the first service leg of a destination-filtered journey.
    The configured journey display name overrides the resolved origin stop name.
    The card's headsign is the journey destination because the source API does
    not expose a first-leg headsign separately.
    """
    rows: list[tuple[datetime, dict[str, Any]]] = []
    seen_departure_ids: set[str] = set()
    resolved_stop_name = ""

    for raw_journey in journeys or ():
        journey = _as_mapping(raw_journey)
        origin = _as_mapping(journey.get("origin_detail"))
        destination = _as_mapping(journey.get("destination_detail"))
        transport = _as_mapping(journey.get("origin_transport_detail"))
        journey_stop_name = origin.get("name")
        if (
            not resolved_stop_name
            and isinstance(journey_stop_name, str)
            and journey_stop_name.strip()
        ):
            resolved_stop_name = journey_stop_name

        estimated_raw = origin.get("departure_time")
        scheduled_raw = origin.get("departure_time_planned") or estimated_raw
        estimated_raw = estimated_raw or scheduled_raw
        scheduled = _parse_timestamp(scheduled_raw)
        estimated = _parse_timestamp(estimated_raw)
        if scheduled is None or estimated is None:
            continue

        line_value = transport.get("line_name_short") or transport.get("line_name")
        line = line_value if isinstance(line_value, str) else str(line_value or "")
        transport_type = transport.get("type")
        mode_key = (
            str(transport_type).strip().casefold() if transport_type is not None else ""
        )
        delay_seconds = int((estimated[1] - scheduled[1]).total_seconds())
        headsign = str(destination.get("name") or destination_name)
        departure_id = _departure_id(
            journey,
            origin_stop_id=origin.get("stop_id"),
            line=line,
            headsign=headsign,
            scheduled=scheduled[0],
        )
        if departure_id in seen_departure_ids:
            continue
        seen_departure_ids.add(departure_id)

        departure = {
            "id": departure_id,
            "line": line,
            "mode": _TRANSPORT_MODE_MAP.get(mode_key, "other"),
            "headsign": headsign,
            "scheduled": scheduled[0],
            "estimated": estimated[0],
            "realtime": delay_seconds != 0,
            "delay": delay_seconds,
        }
        occupancy = transport.get("occupancy")
        if isinstance(occupancy, str) and occupancy:
            departure["occupancy"] = occupancy

        carriage_detail = transport.get("carriage_detail")
        if isinstance(carriage_detail, list):
            departure["occupancy_detail"] = carriage_detail

        notice = _alert_notice(journey.get("alerts"))
        if notice:
            departure["notice"] = notice

        rows.append((estimated[1], departure))

    rows.sort(key=lambda row: row[0])
    departures = [departure for _, departure in rows]
    state = departures[0]["estimated"] if departures else None

    configured_name = (
        journey_display_name.strip() if isinstance(journey_display_name, str) else ""
    )
    attributes = {
        "departures_version": DEPARTURES_VERSION,
        "stop_name": configured_name or resolved_stop_name or origin_name,
        "departures": departures,
        "attribution": attribution,
    }
    if departures:
        # Keep the next service's occupancy available at the sensor level for
        # dashboards and the bundled carriage occupancy card. Departures-card
        # versions that add native occupancy rendering can use the same values
        # from each departure row.
        next_departure = departures[0]
        if "occupancy" in next_departure:
            attributes["occupancy"] = next_departure["occupancy"]
        if "occupancy_detail" in next_departure:
            attributes["occupancy_detail"] = next_departure["occupancy_detail"]

    return state, attributes

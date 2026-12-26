"""Tests for the Transport NSW departures-card data adapter."""

from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest import TestCase

DEPARTURES_MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "ha_transportnsw"
    / "departures.py"
)
DEPARTURES_SPEC = spec_from_file_location(
    "transportnsw_departures", DEPARTURES_MODULE_PATH
)
assert DEPARTURES_SPEC is not None and DEPARTURES_SPEC.loader is not None
DEPARTURES_MODULE = module_from_spec(DEPARTURES_SPEC)
DEPARTURES_SPEC.loader.exec_module(DEPARTURES_MODULE)
build_departures_payload = DEPARTURES_MODULE.build_departures_payload

CONST_MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "ha_transportnsw"
    / "const.py"
)
CONST_SPEC = spec_from_file_location("transportnsw_const", CONST_MODULE_PATH)
assert CONST_SPEC is not None and CONST_SPEC.loader is not None
CONST_MODULE = module_from_spec(CONST_SPEC)
CONST_SPEC.loader.exec_module(CONST_MODULE)


def make_journey(
    *,
    scheduled: str,
    estimated: str,
    line: str = "T1",
    transport_type: str = "Train",
    destination: str = "Epping Station",
    trip_id: str = "gtfs-trip-1",
) -> dict[str, object]:
    """Create a representative journey response from TransportNSWv2."""
    return {
        "origin_gtfs_trip_id": trip_id,
        "origin_detail": {
            "stop_id": "211838",
            "departure_time": estimated,
            "departure_time_planned": scheduled,
        },
        "destination_detail": {"name": destination},
        "origin_transport_detail": {
            "type": transport_type,
            "line_name_short": line,
            "line_name": "T1 North Shore & Western Line",
        },
    }


class BuildDeparturesPayloadTest(TestCase):
    """Verify the output follows departures source format version 1."""

    def test_sorts_departures_and_uses_earliest_estimated_time(self) -> None:
        later = make_journey(
            scheduled="2026-12-25T07:35:00Z",
            estimated="2026-12-25T07:37:00Z",
            trip_id="later-trip",
        )
        earlier = make_journey(
            scheduled="2026-12-25T07:30:00Z",
            estimated="2026-12-25T07:31:00Z",
            trip_id="earlier-trip",
        )

        state, attributes = build_departures_payload(
            [later, earlier],
            origin_name="Cumberland High School",
            destination_name="Epping Station",
            attribution="Data provided by Transport NSW",
        )

        self.assertEqual(state, "2026-12-25T07:31:00Z")
        self.assertEqual(attributes["departures_version"], 1)
        self.assertEqual(attributes["stop_name"], "Cumberland High School")
        self.assertEqual(attributes["attribution"], "Data provided by Transport NSW")
        departures = attributes["departures"]
        self.assertEqual(
            [row["id"] for row in departures],
            [
                "tfnsw:earlier-trip:2026-12-25T07:30:00Z",
                "tfnsw:later-trip:2026-12-25T07:35:00Z",
            ],
        )
        self.assertEqual(departures[0]["headsign"], "Epping Station")

    def test_maps_mode_and_delay_to_card_fields(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T08:00:00Z",
            estimated="2026-12-25T08:02:00Z",
            line="L2",
            transport_type="Light rail",
        )

        _, attributes = build_departures_payload(
            [journey],
            origin_name="Central",
            destination_name="Randwick",
            attribution="Transport NSW",
        )

        departure = attributes["departures"][0]
        self.assertEqual(departure["line"], "L2")
        self.assertEqual(departure["mode"], "tram")
        self.assertEqual(departure["delay"], 120)
        self.assertTrue(departure["realtime"])

    def test_maps_every_configured_transport_mode_to_card_modes(self) -> None:
        modes = {
            "Train": "train",
            "Metro": "metro",
            "Light rail": "tram",
            "Bus": "bus",
            "Coach": "bus",
            "Ferry": "ferry",
            "School bus": "bus",
            "Walk": "other",
            "Unknown mode": "other",
        }
        supported_card_modes = {
            "bus",
            "tram",
            "metro",
            "train",
            "ferry",
            "ship",
            "plane",
            "other",
        }
        configured_modes = set(CONST_MODULE.ORIGIN_TRANSPORT_TYPE_LIST) | set(
            CONST_MODULE.DESTINATION_TRANSPORT_TYPE_LIST
        )
        self.assertTrue(configured_modes.issubset(modes))

        for index, (transport_type, expected_mode) in enumerate(modes.items()):
            with self.subTest(transport_type=transport_type):
                _, attributes = build_departures_payload(
                    [
                        make_journey(
                            scheduled=f"2026-12-25T08:{index:02}:00Z",
                            estimated=f"2026-12-25T08:{index:02}:00Z",
                            transport_type=transport_type,
                            trip_id=f"mode-{index}",
                        )
                    ],
                    origin_name="Cumberland High School",
                    destination_name="Gadigal Station",
                    attribution="Data provided by Transport NSW",
                )

                departure = attributes["departures"][0]
                self.assertEqual(departure["mode"], expected_mode)
                self.assertIn(departure["mode"], supported_card_modes)

        _, attributes = build_departures_payload(
            [
                make_journey(
                    scheduled="2026-12-25T08:10:00Z",
                    estimated="2026-12-25T08:10:00Z",
                    transport_type="Unrecognized future mode",
                    trip_id="future-mode",
                )
            ],
            origin_name="Cumberland High School",
            destination_name="Gadigal Station",
            attribution="Data provided by Transport NSW",
        )
        self.assertEqual(attributes["departures"][0]["mode"], "other")

    def test_keeps_six_unique_departures_for_the_card(self) -> None:
        journeys = [
            make_journey(
                scheduled=f"2026-12-25T08:{minute:02}:00Z",
                estimated=f"2026-12-25T08:{minute:02}:00Z",
                trip_id=f"trip-{minute}",
            )
            for minute in range(6)
        ]

        _, attributes = build_departures_payload(
            journeys,
            origin_name="Cumberland High School",
            destination_name="Gadigal Station",
            attribution="Data provided by Transport NSW",
        )

        self.assertEqual(len(attributes["departures"]), 6)

    def test_emits_card_ready_walk_departure_without_a_line(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T08:00:00Z",
            estimated="2026-12-25T08:00:00Z",
            line="",
            transport_type="Walk",
            destination="Gadigal Station",
        )
        journey["origin_transport_detail"].pop("line_name_short")
        journey["origin_transport_detail"].pop("line_name")

        state, attributes = build_departures_payload(
            [journey],
            origin_name="Cumberland High School",
            destination_name="Gadigal Station",
            attribution="Data provided by Transport NSW",
        )

        departure = attributes["departures"][0]
        self.assertEqual(state, departure["estimated"])
        self.assertEqual(departure["mode"], "other")
        self.assertEqual(departure["line"], "")
        self.assertEqual(departure["headsign"], "Gadigal Station")
        self.assertTrue(
            {
                "id",
                "line",
                "mode",
                "headsign",
                "scheduled",
                "estimated",
            }.issubset(departure)
        )

    def test_duplicate_itineraries_for_the_same_first_vehicle_show_once(self) -> None:
        first = make_journey(
            scheduled="2026-12-25T08:00:00Z",
            estimated="2026-12-25T08:00:00Z",
            trip_id="shared-first-vehicle",
        )
        second = make_journey(
            scheduled="2026-12-25T08:00:00Z",
            estimated="2026-12-25T08:00:00Z",
            trip_id="shared-first-vehicle",
            destination="Epping Station via different transfer",
        )

        _, attributes = build_departures_payload(
            [first, second],
            origin_name="Central",
            destination_name="Epping Station",
            attribution="Transport NSW",
        )

        self.assertEqual(len(attributes["departures"]), 1)

    def test_missing_planned_time_falls_back_to_estimated_time(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T09:00:00Z",
            estimated="2026-12-25T09:00:00Z",
        )
        journey["origin_detail"].pop("departure_time_planned")

        state, attributes = build_departures_payload(
            [journey],
            origin_name="Central",
            destination_name="Epping",
            attribution="Transport NSW",
        )

        self.assertEqual(state, "2026-12-25T09:00:00Z")
        self.assertEqual(
            attributes["departures"][0]["scheduled"],
            attributes["departures"][0]["estimated"],
        )
        self.assertFalse(attributes["departures"][0]["realtime"])

    def test_invalid_departure_times_are_omitted(self) -> None:
        state, attributes = build_departures_payload(
            [{"origin_detail": {"departure_time": "not-a-time"}}],
            origin_name="Central",
            destination_name="Epping",
            attribution="Transport NSW",
        )

        self.assertIsNone(state)
        self.assertEqual(attributes["departures"], [])

    def test_uses_configured_journey_display_name(self) -> None:
        _, attributes = build_departures_payload(
            [
                make_journey(
                    scheduled="2026-12-25T10:00:00Z", estimated="2026-12-25T10:00:00Z"
                )
            ],
            origin_name="Cumberland High School",
            destination_name="Epping Station",
            attribution="Transport NSW",
            journey_display_name="To Epping Station",
        )

        self.assertEqual(attributes["stop_name"], "To Epping Station")

    def test_uses_resolved_origin_name_when_a_device_tracker_moves(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T10:00:00Z",
            estimated="2026-12-25T10:00:00Z",
        )
        journey["origin_detail"]["name"] = "Pennant Hills Station"

        _, attributes = build_departures_payload(
            [journey],
            origin_name="Chris's phone",
            destination_name="Epping Station",
            attribution="Transport NSW",
        )

        self.assertEqual(attributes["stop_name"], "Pennant Hills Station")


if __name__ == "__main__":
    from unittest import main

    main()

"""Tests for the Transport NSW departures-card data adapter."""

from __future__ import annotations

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest import TestCase

DEPARTURES_MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "transportnsw_departures"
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
    / "transportnsw_departures"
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

    def test_exposes_next_departure_occupancy_on_the_source_sensor(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T10:00:00Z",
            estimated="2026-12-25T10:00:00Z",
        )
        carriage_detail = [
            {"carriage": "A", "occupancy": 1},
            {"carriage": "B", "occupancy": 2},
        ]
        journey["origin_transport_detail"].update(
            {"occupancy": "FEW_SEATS", "carriage_detail": carriage_detail}
        )

        _, attributes = build_departures_payload(
            [journey],
            origin_name="Central",
            destination_name="Epping Station",
            attribution="Transport NSW",
        )

        departure = attributes["departures"][0]
        self.assertEqual(departure["occupancy"], "FEW_SEATS")
        self.assertEqual(departure["occupancy_detail"], carriage_detail)
        self.assertEqual(attributes["occupancy"], "FEW_SEATS")
        self.assertEqual(attributes["occupancy_detail"], carriage_detail)

    def test_maps_transport_nsw_alert_text_to_departure_notice(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T10:00:00Z",
            estimated="2026-12-25T10:00:00Z",
        )
        journey["alerts"] = [
            {"properties": {"smsText": "Minor timetable adjustment"}},
            {"properties": {"smsText": "Minor timetable adjustment"}},
        ]

        _, attributes = build_departures_payload(
            [journey],
            origin_name="Central",
            destination_name="Epping Station",
            attribution="Transport NSW",
        )

        self.assertEqual(
            attributes["departures"][0]["notice"], "Minor timetable adjustment"
        )

    def test_skips_alerts_without_usable_notice_text(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T10:00:00Z",
            estimated="2026-12-25T10:00:00Z",
        )
        journey["alerts"] = [
            None,
            {"properties": {"smsText": ""}},
            {"properties": {"speechText": "   "}},
            {"properties": {"speechText": "Use platform 2"}},
        ]

        _, attributes = build_departures_payload(
            [journey],
            origin_name="Central",
            destination_name="Epping Station",
            attribution="Transport NSW",
        )

        self.assertEqual(attributes["departures"][0]["notice"], "Use platform 2")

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

    def test_handles_missing_and_malformed_trip_data(self) -> None:
        empty_time = make_journey(
            scheduled="",
            estimated="",
            trip_id="empty-time",
        )
        malformed_origin = {"origin_detail": None}

        for journeys in (None, [], [None, [], malformed_origin, empty_time]):
            with self.subTest(journeys=journeys):
                state, attributes = build_departures_payload(
                    journeys,
                    origin_name="Configured origin",
                    destination_name="Configured destination",
                    attribution="Transport NSW",
                )

                self.assertIsNone(state)
                self.assertEqual(attributes["departures"], [])
                self.assertEqual(attributes["stop_name"], "Configured origin")

    def test_uses_planned_time_and_trip_id_fallbacks(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T09:00:00",
            estimated="",
            trip_id="",
        )
        journey["origin_gtfs_trip_id"] = ""
        journey["origin_real_time_trip_id"] = 42
        journey["origin_detail"]["departure_time"] = None
        journey["origin_transport_detail"]["line_name_short"] = ""
        journey["origin_transport_detail"]["line_name"] = 123
        journey["destination_detail"]["name"] = None

        state, attributes = build_departures_payload(
            [journey],
            origin_name="Configured origin",
            destination_name="Configured destination",
            attribution="Transport NSW",
        )

        departure = attributes["departures"][0]
        self.assertEqual(state, "2026-12-25T09:00:00")
        self.assertEqual(departure["id"], "tfnsw:42:2026-12-25T09:00:00")
        self.assertEqual(departure["line"], "123")
        self.assertEqual(departure["headsign"], "Configured destination")
        self.assertEqual(departure["mode"], "train")
        self.assertFalse(departure["realtime"])

    def test_falls_back_to_unknown_departure_fields(self) -> None:
        journey = make_journey(
            scheduled="2026-12-25T09:05:00Z",
            estimated="2026-12-25T09:00:00Z",
            trip_id="invalid-id",
        )
        journey["origin_gtfs_trip_id"] = 1.5
        journey["origin_detail"].pop("stop_id")
        journey["origin_detail"].pop("name", None)
        journey["origin_transport_detail"]["type"] = None
        journey["origin_transport_detail"].pop("line_name_short")
        journey["origin_transport_detail"].pop("line_name")
        journey["destination_detail"]["name"] = ""

        state, attributes = build_departures_payload(
            [journey],
            origin_name="Fallback origin",
            destination_name="Fallback destination",
            attribution="Transport NSW",
        )

        departure = attributes["departures"][0]
        self.assertEqual(state, "2026-12-25T09:00:00Z")
        self.assertEqual(
            departure["id"],
            "tfnsw:unknown:unknown:Fallback destination:2026-12-25T09:05:00Z",
        )
        self.assertEqual(departure["line"], "")
        self.assertEqual(departure["mode"], "other")
        self.assertEqual(departure["headsign"], "Fallback destination")
        self.assertEqual(attributes["stop_name"], "Fallback origin")
        self.assertTrue(departure["realtime"])


if __name__ == "__main__":
    from unittest import main

    main()

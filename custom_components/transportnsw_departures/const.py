"""Constants for the Transport NSW Departures integration"""

import json
from pathlib import Path

DOMAIN = "transportnsw_departures"
DEFAULT_SCAN_INTERVAL = 60
MIN_SCAN_INTERVAL = 30
MIN_AUTO_SCAN_INTERVAL = 5

# API stuff
API_DAILY_LIMIT = 60000
AVERAGE_CALLS_PER_JOURNEY = 3
AVERAGE_API_CALLS_WINDOW = 5
STORAGE_VERSION = 1

# API usage tracking
API_CALLS = "api_calls"
AVERAGE_API_CALLS = "average_api_calls"

# Optional config entry settings
CONF_API_PERCENT = "auto_interval_api_percent"
DEFAULT_API_PERCENT = 95
CONF_REQUEST_LOCATION_UPDATE = "request_location_update"
DEFAULT_REQUEST_LOCATION_UPDATE = False

# Mandatory subentry data
CONF_ORIGIN_TYPE = "origin_type"
CONF_ORIGIN_ID = "origin_id"
CONF_ORIGIN_NAME = "origin_name"
CONF_DESTINATION_ID = "destination_id"
CONF_DESTINATION_NAME = "destination_name"
CONF_TRIP_WAIT_TIME = "trip_wait_time"
CONF_CREATE_REVERSE_TRIP = "create_reverse_trip"

# Optional subentry settings
CONF_ORIGIN_TRANSPORT_TYPE = "origin_transport_type"
CONF_DESTINATION_TRANSPORT_TYPE = "destination_transport_type"
CONF_RUN_FILTER = "run_filter"
CONF_ROUTE_FILTER = "route_filter"
CONF_MAX_CHANGES = "max_changes"
CONF_JOURNEY_DISPLAY_NAME = "journey_display_name"
CONF_ALERT_SEVERITY = "alert_severity"
CONF_ALERT_TYPES = "alert_types"
CONF_INCLUDE_ALERTS = "alerts"
DEFAULT_INCLUDE_ALERTS = False
CONF_TRIPS_TO_CREATE = "trips_to_create"
CONF_START_TIME = "start_time"
CONF_END_TIME = "end_time"
DEFAULT_START_TIME = "00:00:00"
DEFAULT_END_TIME = "23:59:59"

CONF_INCLUDE_REALTIME_LOCATION = "include_realtime_location"

# Device tracker options
CONF_FIRST_LEG_DEVICE_TRACKER = "first_leg_device_tracker"
CONF_FIRST_LEG_DEVICE_TRACKER_FRIENDLY = "First leg transport"
CONF_LAST_LEG_DEVICE_TRACKER = "last_leg_device_tracker"
CONF_LAST_LEG_DEVICE_TRACKER_FRIENDLY = "Last leg transport"
CONF_ORIGIN_DEVICE_TRACKER = "origin_device_tracker"
CONF_ORIGIN_DEVICE_TRACKER_FRIENDLY = "Origin location"
CONF_DESTINATION_DEVICE_TRACKER = "destination_device_tracker"
CONF_DESTINATION_DEVICE_TRACKER_FRIENDLY = "Destination location"

ORIGIN_TRANSPORT_TYPE_LIST = [
    "Train",
    "Metro",
    "Light rail",
    "Bus",
    "Coach",
    "Ferry",
    "School bus",
    "Walk",
]
DESTINATION_TRANSPORT_TYPE_LIST = [
    "Train",
    "Metro",
    "Light rail",
    "Bus",
    "Coach",
    "Ferry",
    "School bus",
    "Walk",
]
ALL_TRANSPORT_TYPE_STRING = [
    "1",
    "2",
    "4",
    "5",
    "7",
    "9",
    "11",
    "99",
]

# Changes info
ATTR_CHANGES_LIST = "changes_list"
ATTR_LOCATIONS_LIST = "locations_list"

# Sensor defaults
DEFAULT_CREATE_REVERSE_TRIP = False
DEFAULT_FIRST_LEG_DEVICE_TRACKER = "never"
DEFAULT_LAST_LEG_DEVICE_TRACKER = "never"
DEFAULT_ORIGIN_DEVICE_TRACKER = "if_device_tracker_journey"
DEFAULT_DESTINATION_DEVICE_TRACKER = "never"
DEFAULT_TRIP_WAIT_TIME = 10
DEFAULT_TRANSPORT_TYPE_SELECTOR = ["Train", "Metro", "Light rail", "Bus", "Ferry"]
DEFAULT_TRANSPORT_TYPE = ["1", "2", "4", "5", "9"]
DEFAULT_RUN_FILTER = ""
DEFAULT_ROUTE_FILTER = ""
DEFAULT_MAX_CHANGES = 2
DEFAULT_ALERT_TYPES = [
    "lineinfo",
    "stopinfo",
    "routeinfo",
    "stopblocking",
    "bannerinfo",
]
DEFAULT_ALERT_SEVERITY = "high"
DEFAULT_TRIPS_TO_CREATE = 1
# Transport NSW returns at most five or six trips, even when more are requested.
MAX_TRIPS_TO_RETRIEVE = 6

# SubentryFlow defaults
MAX_TRIP_WAIT_TIME = 60
MAX_MAX_CHANGES = 5

# Misc
ORIGIN_LATITUDE = "origin_latitude"
ORIGIN_LONGITUDE = "origin_longitude"
DESTINATION_LATITUDE = "destination_latitude"
DESTINATION_LONGITUDE = "destination_longitude"

# Lovelace card stuff
## Read version from manifest.json
MANIFEST_PATH = Path(__file__).parent / "manifest.json"
with open(MANIFEST_PATH, encoding="utf-8") as f:
    INTEGRATION_VERSION = json.load(f).get("version", "0.0.0")

## Base URL for frontend resources
# Keep the existing dashboard resource URL stable across the integration-domain rename.
URL_BASE = "/ha_transportnsw"

## List of JavaScript modules to register
JSMODULES = [
    {
        "name": "Transport NSW vehicle occupancy card",
        "filename": "vehicle-occupancy-card.js",
        "version": INTEGRATION_VERSION,
    }
]

# Transport for NSW constants
TFNSW_ATTRIBUTION = "Data provided by Transport NSW"
TFNSW_REGISTRATION = "https://opendata.transport.nsw.gov.au/data/user/register"
TFNSW_STOPFINDER = "https://transportnsw.info/routes/"

# Subentry stuff
SUBENTRY_TYPE_JOURNEY = "subentry_journey"
STOP_TEST_ID = "200060"  # Central station

# Lookups and mapping dictionaries
JOURNEY_ICONS = {
    "Train": "mdi:train",
    "Metro": "mdi:train-variant",
    "Lightrail": "mdi:tram",
    "Light rail": "mdi:tram",
    "Bus": "mdi:bus",
    "Coach": "mdi:bus",
    "Ferry": "mdi:ferry",
    "Schoolbus": "mdi:bus",
    "School bus": "mdi:bus",
    "Walk": "mdi:walk",
    "n/a": "mdi:train",
    "unavailable": "mdi:train",
    None: "mdi:train",
}

DEVICE_TRACKER_LOOKUPS = {
    CONF_FIRST_LEG_DEVICE_TRACKER: "first leg vehicle",
    CONF_LAST_LEG_DEVICE_TRACKER: "last leg vehicle",
    CONF_ORIGIN_DEVICE_TRACKER: "first stop",
    CONF_DESTINATION_DEVICE_TRACKER: "last stop",
}

TRANSPORT_TYPE = {
    #    0:   "All",
    1: "Train",
    2: "Metro",
    4: "Light rail",
    5: "Bus",
    7: "Coach",
    9: "Ferry",
    11: "School bus",
    99: "Walk",
    100: "Walk",
}

ALERT_PRIORITIES = {
    "none": 0,
    "verylow": 1,
    "low": 2,
    "normal": 3,
    "high": 4,
    "veryhigh": 5,
}

# TRAIN_SETS = {
#     "A": "Waratah",
#     "B": "Waratah Series 2",
#     "C": "C-set",
#     "D": "Mariyung",
#     "H": "Oscar",
#     "J": "Hunter",
#     "K": "K-set",
#     "M": "Millennium",
#     "N": "Endeavour",
#     "P": "Xplorer",
#     "T": "Tangara",
#     "V": "V-set",
#     "X": "XPT",
# }

__all__ = [name for name in globals() if name.isupper()]

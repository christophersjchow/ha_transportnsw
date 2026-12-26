"""Pure selection of optional sensor profiles for journey subentries."""

from __future__ import annotations

from typing import Any, Mapping

from .const import (
    CONF_CHANGES_SENSOR,
    CONF_DELAY_SENSOR,
    CONF_DESTINATION_DETAIL_SENSOR,
    CONF_DESTINATION_DEVICE_TRACKER,
    CONF_DESTINATION_NAME_SENSOR,
    CONF_DURATION_SENSOR,
    CONF_FIRST_LEG_DEPARTURE_TIME_SENSOR,
    CONF_FIRST_LEG_DEVICE_TRACKER,
    CONF_FIRST_LEG_LINE_NAME_SENSOR,
    CONF_FIRST_LEG_LINE_NAME_SHORT_SENSOR,
    CONF_FIRST_LEG_OCCUPANCY_DETAIL_SENSOR,
    CONF_FIRST_LEG_OCCUPANCY_SENSOR,
    CONF_FIRST_LEG_RUN_NAME_SENSOR,
    CONF_FIRST_LEG_TRAIN_SET_SENSOR,
    CONF_FIRST_LEG_TRANSPORT_NAME_SENSOR,
    CONF_FIRST_LEG_TRANSPORT_TYPE_SENSOR,
    CONF_LAST_LEG_ARRIVAL_TIME_SENSOR,
    CONF_LAST_LEG_DEVICE_TRACKER,
    CONF_LAST_LEG_LINE_NAME_SENSOR,
    CONF_LAST_LEG_LINE_NAME_SHORT_SENSOR,
    CONF_LAST_LEG_OCCUPANCY_DETAIL_SENSOR,
    CONF_LAST_LEG_OCCUPANCY_SENSOR,
    CONF_LAST_LEG_RUN_NAME_SENSOR,
    CONF_LAST_LEG_TRAIN_SET_SENSOR,
    CONF_LAST_LEG_TRANSPORT_NAME_SENSOR,
    CONF_LAST_LEG_TRANSPORT_TYPE_SENSOR,
    CONF_ORIGIN_DETAIL_SENSOR,
    CONF_ORIGIN_DEVICE_TRACKER,
    CONF_ORIGIN_NAME_SENSOR,
    DEFAULT_DESTINATION_DEVICE_TRACKER,
    DEFAULT_FIRST_LEG_DEVICE_TRACKER,
    DEFAULT_LAST_LEG_DEVICE_TRACKER,
    DEFAULT_ORIGIN_DEVICE_TRACKER,
)


def get_optional_sensors(subentry_data: Mapping[str, Any]) -> dict[str, Any]:
    # Return the current subentry options in the same format as 'set_optional_sensors' for comparison
    optional_sensors = {}

    for option_group in [
        "time_and_change_sensors",
        "origin_sensors",
        "destination_sensors",
        "device_trackers",
    ]:
        if option_group in subentry_data:
            optional_sensors[option_group] = subentry_data[option_group]

    return optional_sensors


def set_optional_sensors(sensor_creation: str) -> dict[str, dict[str, bool | str]]:
    # Determine which optional sensors to create

    # These are for the new integration
    if sensor_creation == "changes_and_times":
        sensor_options = {
            "time_and_change_sensors": {
                CONF_CHANGES_SENSOR: True,
                CONF_DELAY_SENSOR: True,
                CONF_FIRST_LEG_DEPARTURE_TIME_SENSOR: True,
                CONF_LAST_LEG_ARRIVAL_TIME_SENSOR: True,
                CONF_DURATION_SENSOR: True,
            },
            "origin_sensors": {
                CONF_ORIGIN_NAME_SENSOR: False,
                CONF_ORIGIN_DETAIL_SENSOR: False,
                CONF_FIRST_LEG_RUN_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_FIRST_LEG_TRAIN_SET_SENSOR: False,
            },
            "destination_sensors": {
                CONF_DESTINATION_NAME_SENSOR: False,
                CONF_DESTINATION_DETAIL_SENSOR: False,
                CONF_LAST_LEG_RUN_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_LAST_LEG_TRAIN_SET_SENSOR: False,
            },
            "device_trackers": {
                CONF_FIRST_LEG_DEVICE_TRACKER: DEFAULT_FIRST_LEG_DEVICE_TRACKER,
                CONF_LAST_LEG_DEVICE_TRACKER: DEFAULT_FIRST_LEG_DEVICE_TRACKER,
                CONF_ORIGIN_DEVICE_TRACKER: DEFAULT_ORIGIN_DEVICE_TRACKER,
                CONF_DESTINATION_DEVICE_TRACKER: DEFAULT_DESTINATION_DEVICE_TRACKER,
            },
        }

    elif sensor_creation == "verbose":
        sensor_options = {
            "time_and_change_sensors": {
                CONF_CHANGES_SENSOR: True,
                CONF_DELAY_SENSOR: True,
                CONF_FIRST_LEG_DEPARTURE_TIME_SENSOR: True,
                CONF_LAST_LEG_ARRIVAL_TIME_SENSOR: True,
                CONF_DURATION_SENSOR: True,
            },
            "origin_sensors": {
                CONF_ORIGIN_NAME_SENSOR: True,
                CONF_ORIGIN_DETAIL_SENSOR: True,
                CONF_FIRST_LEG_RUN_NAME_SENSOR: True,
                CONF_FIRST_LEG_LINE_NAME_SENSOR: True,
                CONF_FIRST_LEG_LINE_NAME_SHORT_SENSOR: True,
                CONF_FIRST_LEG_TRANSPORT_TYPE_SENSOR: True,
                CONF_FIRST_LEG_TRANSPORT_NAME_SENSOR: True,
                CONF_FIRST_LEG_OCCUPANCY_SENSOR: True,
                CONF_FIRST_LEG_OCCUPANCY_DETAIL_SENSOR: True,
                CONF_FIRST_LEG_TRAIN_SET_SENSOR: True,
            },
            "destination_sensors": {
                CONF_DESTINATION_NAME_SENSOR: True,
                CONF_DESTINATION_DETAIL_SENSOR: True,
                CONF_LAST_LEG_RUN_NAME_SENSOR: True,
                CONF_LAST_LEG_LINE_NAME_SENSOR: True,
                CONF_LAST_LEG_LINE_NAME_SHORT_SENSOR: True,
                CONF_LAST_LEG_TRANSPORT_TYPE_SENSOR: True,
                CONF_LAST_LEG_TRANSPORT_NAME_SENSOR: True,
                CONF_LAST_LEG_OCCUPANCY_SENSOR: True,
                CONF_LAST_LEG_OCCUPANCY_DETAIL_SENSOR: True,
                CONF_LAST_LEG_TRAIN_SET_SENSOR: True,
            },
            "device_trackers": {
                CONF_FIRST_LEG_DEVICE_TRACKER: "always",
                CONF_LAST_LEG_DEVICE_TRACKER: "if_not_duplicated",
                CONF_ORIGIN_DEVICE_TRACKER: "always",
                CONF_DESTINATION_DEVICE_TRACKER: "always",
            },
        }

    # These are for migration entries
    elif sensor_creation == "basic":
        sensor_options = {
            "time_and_change_sensors": {
                CONF_CHANGES_SENSOR: True,
                CONF_DELAY_SENSOR: False,
                CONF_FIRST_LEG_DEPARTURE_TIME_SENSOR: False,
                CONF_LAST_LEG_ARRIVAL_TIME_SENSOR: True,
                CONF_DURATION_SENSOR: False,
            },
            "origin_sensors": {
                CONF_ORIGIN_NAME_SENSOR: False,
                CONF_ORIGIN_DETAIL_SENSOR: False,
                CONF_FIRST_LEG_RUN_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_FIRST_LEG_TRAIN_SET_SENSOR: False,
            },
            "destination_sensors": {
                CONF_DESTINATION_NAME_SENSOR: False,
                CONF_DESTINATION_DETAIL_SENSOR: False,
                CONF_LAST_LEG_RUN_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_LAST_LEG_TRAIN_SET_SENSOR: False,
            },
            "device_trackers": {
                CONF_FIRST_LEG_DEVICE_TRACKER: DEFAULT_FIRST_LEG_DEVICE_TRACKER,
                CONF_LAST_LEG_DEVICE_TRACKER: DEFAULT_LAST_LEG_DEVICE_TRACKER,
                CONF_ORIGIN_DEVICE_TRACKER: DEFAULT_ORIGIN_DEVICE_TRACKER,
                CONF_DESTINATION_DEVICE_TRACKER: DEFAULT_DESTINATION_DEVICE_TRACKER,
            },
        }

    elif sensor_creation == "medium":
        sensor_options = {
            "time_and_change_sensors": {
                CONF_CHANGES_SENSOR: True,
                CONF_DELAY_SENSOR: False,
                CONF_FIRST_LEG_DEPARTURE_TIME_SENSOR: False,
                CONF_LAST_LEG_ARRIVAL_TIME_SENSOR: True,
                CONF_DURATION_SENSOR: True,
            },
            "origin_sensors": {
                CONF_ORIGIN_NAME_SENSOR: True,
                CONF_ORIGIN_DETAIL_SENSOR: True,
                CONF_FIRST_LEG_RUN_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_FIRST_LEG_TRAIN_SET_SENSOR: False,
            },
            "destination_sensors": {
                CONF_DESTINATION_NAME_SENSOR: False,
                CONF_DESTINATION_DETAIL_SENSOR: True,
                CONF_LAST_LEG_RUN_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_LAST_LEG_TRAIN_SET_SENSOR: False,
            },
            "device_trackers": {
                CONF_FIRST_LEG_DEVICE_TRACKER: DEFAULT_FIRST_LEG_DEVICE_TRACKER,
                CONF_LAST_LEG_DEVICE_TRACKER: DEFAULT_LAST_LEG_DEVICE_TRACKER,
                CONF_ORIGIN_DEVICE_TRACKER: DEFAULT_ORIGIN_DEVICE_TRACKER,
                CONF_DESTINATION_DEVICE_TRACKER: DEFAULT_DESTINATION_DEVICE_TRACKER,
            },
        }

    else:
        sensor_options = {
            "time_and_change_sensors": {
                CONF_CHANGES_SENSOR: False,
                CONF_DELAY_SENSOR: False,
                CONF_FIRST_LEG_DEPARTURE_TIME_SENSOR: False,
                CONF_LAST_LEG_ARRIVAL_TIME_SENSOR: False,
                CONF_DURATION_SENSOR: False,
            },
            "origin_sensors": {
                CONF_ORIGIN_NAME_SENSOR: False,
                CONF_ORIGIN_DETAIL_SENSOR: False,
                CONF_FIRST_LEG_RUN_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SENSOR: False,
                CONF_FIRST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_FIRST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_SENSOR: False,
                CONF_FIRST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_FIRST_LEG_TRAIN_SET_SENSOR: False,
            },
            "destination_sensors": {
                CONF_DESTINATION_NAME_SENSOR: False,
                CONF_DESTINATION_DETAIL_SENSOR: False,
                CONF_LAST_LEG_RUN_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SENSOR: False,
                CONF_LAST_LEG_LINE_NAME_SHORT_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_TYPE_SENSOR: False,
                CONF_LAST_LEG_TRANSPORT_NAME_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_SENSOR: False,
                CONF_LAST_LEG_OCCUPANCY_DETAIL_SENSOR: False,
                CONF_LAST_LEG_TRAIN_SET_SENSOR: False,
            },
            "device_trackers": {
                CONF_FIRST_LEG_DEVICE_TRACKER: DEFAULT_FIRST_LEG_DEVICE_TRACKER,
                CONF_LAST_LEG_DEVICE_TRACKER: DEFAULT_LAST_LEG_DEVICE_TRACKER,
                CONF_ORIGIN_DEVICE_TRACKER: DEFAULT_ORIGIN_DEVICE_TRACKER,
                CONF_DESTINATION_DEVICE_TRACKER: DEFAULT_DESTINATION_DEVICE_TRACKER,
            },
        }

    return sensor_options

"""Expose Transport NSW journeys as Departures card source sensors."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from . import TransportNSWConfigEntry
from .const import (
    CONF_DESTINATION_NAME,
    CONF_JOURNEY_DISPLAY_NAME,
    CONF_ORIGIN_NAME,
    DOMAIN,
    SUBENTRY_TYPE_JOURNEY,
    TFNSW_ATTRIBUTION,
)
from .coordinator import TransportNSWCoordinator
from .departures import build_departures_payload


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: TransportNSWConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up one Departures source sensor for each configured journey."""
    coordinator: TransportNSWCoordinator = config_entry.runtime_data.coordinator
    entities = [
        TransportNSWDeparturesSensor(coordinator, subentry)
        for subentry in config_entry.subentries.values()
        if subentry.subentry_type == SUBENTRY_TYPE_JOURNEY
    ]
    for entity in entities:
        async_add_entities(
            [entity], config_subentry_id=entity.subentry.subentry_id
        )


class TransportNSWDeparturesSensor(CoordinatorEntity, SensorEntity):
    """Expose a journey in the Departures card source format."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:train"
    _unrecorded_attributes = frozenset({"departures", "occupancy_detail"})

    def __init__(
        self,
        coordinator: TransportNSWCoordinator,
        subentry: ConfigSubentry,
    ) -> None:
        """Initialize the journey departures sensor."""
        super().__init__(coordinator)
        self.subentry = subentry
        self._attr_unique_id = f"{subentry.subentry_id}_departures"
        self._attr_name = (
            f"{subentry.data[CONF_ORIGIN_NAME]} to "
            f"{subentry.data[CONF_DESTINATION_NAME]} departure board"
        )

    @property
    def device_info(self) -> dict[str, Any]:
        """Return the journey device associated with this sensor."""
        return {
            "identifiers": {
                (DOMAIN, f"{self.subentry.subentry_id}_departure_board")
            },
            "name": (
                f"{self.subentry.data[CONF_ORIGIN_NAME]} to "
                f"{self.subentry.data[CONF_DESTINATION_NAME]} departure board"
            ),
            "manufacturer": "Transport for NSW",
        }

    def _payload(self) -> tuple[str | None, dict[str, Any]]:
        """Build the current sensor state and departures attributes."""
        coordinator_data = self.coordinator.data or {}
        journeys = coordinator_data.get(self.subentry.subentry_id, [])
        return build_departures_payload(
            journeys,
            origin_name=self.subentry.data[CONF_ORIGIN_NAME],
            destination_name=self.subentry.data[CONF_DESTINATION_NAME],
            attribution=TFNSW_ATTRIBUTION,
            journey_display_name=self.subentry.data.get(CONF_JOURNEY_DISPLAY_NAME, ""),
        )

    @property
    def native_value(self) -> datetime | None:
        """Return the estimated time of the next departure."""
        next_departure, _ = self._payload()
        if next_departure is None:
            return None

        timestamp = dt_util.parse_datetime(next_departure)
        return dt_util.as_local(timestamp) if timestamp is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the departures source attributes, including occupancy data."""
        _, attributes = self._payload()
        return attributes

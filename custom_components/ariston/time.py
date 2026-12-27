"""Support for Ariston time entities."""

from __future__ import annotations

import datetime as dt
import logging

from homeassistant.components.time import TimeEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import ARISTON_TIME_TYPES, DOMAIN, AristonTimeEntityDescription
from .coordinator import DeviceDataUpdateCoordinator
from .entity import AristonEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
) -> None:
    """Set up the Ariston time entities from config entry."""
    ariston_times: list[AristonTime] = []

    for description in ARISTON_TIME_TYPES:
        coordinator: DeviceDataUpdateCoordinator = hass.data[DOMAIN][entry.unique_id][
            description.coordinator
        ]
        if (
            coordinator
            and coordinator.device
            and coordinator.device.are_device_features_available(
                description.device_features,
                description.system_types,
                description.whe_types,
            )
        ):
            ariston_times.append(AristonTime(coordinator, description))

    async_add_entities(ariston_times)


class AristonTime(AristonEntity, TimeEntity):
    """Base class for specific Ariston time entities."""

    def __init__(
        self,
        coordinator: DeviceDataUpdateCoordinator,
        description: AristonTimeEntityDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator, description)

    @property
    def native_value(self) -> dt.time | None:
        """Return the current time value."""
        minutes = self.entity_description.get_native_value(self)
        if minutes is None:
            return None
        total_minutes = int(minutes) % (24 * 60)
        return dt.time(hour=total_minutes // 60, minute=total_minutes % 60)

    async def async_set_value(self, value: dt.time) -> None:
        """Update the current time value."""
        minutes = value.hour * 60 + value.minute
        await self.entity_description.set_native_value(self, minutes)
        self.coordinator.async_update_listeners()

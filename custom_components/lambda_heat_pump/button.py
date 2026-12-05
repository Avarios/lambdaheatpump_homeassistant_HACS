"""One-shot commands for Lambda heat pump modules."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    BOILER_IMMEDIATE_DHW,
    CONF_NUM_BOILERS,
    DOMAIN,
    INDEX_BOILER,
    MODULE_BOILER,
    calc_register_address,
)
from .coordinator import LambdaCoordinator
from .entity_base import LambdaBaseEntity


class LambdaImmediateHotWaterButton(LambdaBaseEntity, ButtonEntity):
    """Start an immediate domestic hot water charge once."""

    _attr_icon = "mdi:water-boiler"

    def __init__(self, coordinator: LambdaCoordinator, entry_id: str, subindex: int) -> None:
        super().__init__(coordinator, entry_id, MODULE_BOILER, subindex, BOILER_IMMEDIATE_DHW)
        self._address = calc_register_address(INDEX_BOILER, subindex, BOILER_IMMEDIATE_DHW.number)

    async def async_press(self) -> None:
        """Request a single charge; never add the command to periodic writes."""
        if not await self.coordinator.async_write_once(self._address, 1):
            raise HomeAssistantError(f"Failed to start hot water charge at register {self._address}")
        await self.coordinator.async_request_refresh()


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create one button for each configured domestic hot water module."""
    coordinator: LambdaCoordinator = hass.data[DOMAIN][config_entry.entry_id]["coordinator"]
    config = {**config_entry.data, **config_entry.options}
    async_add_entities([
        LambdaImmediateHotWaterButton(coordinator, config_entry.entry_id, subindex)
        for subindex in range(config.get(CONF_NUM_BOILERS, 0))
    ])

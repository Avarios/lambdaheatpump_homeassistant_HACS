"""Momentary switch for voice assistants and Matter bridges."""
from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .button import async_start_hot_water, boiler_available
from .const import (
    BOILER_IMMEDIATE_DHW,
    CONF_NUM_BOILERS,
    DOMAIN,
    INDEX_BOILER,
    MODULE_BOILER,
    calc_register_address,
)
from .coordinator import LambdaCoordinator
from .entity import LambdaBaseEntity


PARALLEL_UPDATES = 1


class LambdaHotWaterTriggerSwitch(LambdaBaseEntity, SwitchEntity):
    """Send a one-shot hot water request and return to off."""

    _attr_icon = "mdi:water-boiler"
    _attr_is_on = False

    def __init__(self, coordinator: LambdaCoordinator, entry_id: str, subindex: int) -> None:
        super().__init__(coordinator, entry_id, MODULE_BOILER, subindex, BOILER_IMMEDIATE_DHW)
        self._attr_unique_id += "_trigger_switch"
        self._attr_name = "Warmwasser Start" if subindex == 0 else f"Warmwasser {subindex + 1} Start"
        self._address = calc_register_address(INDEX_BOILER, subindex, BOILER_IMMEDIATE_DHW.number)
        self._boiler_start = calc_register_address(INDEX_BOILER, subindex, 0)
        self._trigger_lock = asyncio.Lock()

    @property
    def available(self) -> bool:
        """Return whether the configured boiler is readable."""
        return boiler_available(self.coordinator, self._boiler_start)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Request a single charge; reset even if the request fails."""
        if self._trigger_lock.locked():
            return
        async with self._trigger_lock:
            self._attr_is_on = True
            self.async_write_ha_state()
            try:
                await async_start_hot_water(self.coordinator, self._address)
            finally:
                self._attr_is_on = False
                self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Do not cancel or alter an already requested charge."""


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create one momentary trigger switch for each configured boiler."""
    coordinator: LambdaCoordinator = config_entry.runtime_data.coordinator
    config = {**config_entry.data, **config_entry.options}
    async_add_entities([
        LambdaHotWaterTriggerSwitch(coordinator, config_entry.entry_id, subindex)
        for subindex in range(config.get(CONF_NUM_BOILERS, 0))
    ])

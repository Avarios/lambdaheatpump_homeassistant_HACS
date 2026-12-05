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


def boiler_available(coordinator: LambdaCoordinator, start: int) -> bool:
    """Use readable boiler registers to check connection and module availability."""
    data = coordinator.data
    return bool(
        data is not None
        and coordinator.last_update_success
        and any(start + number in data for number in (0, 1, 2, 3, 4, 5, 50))
    )


async def async_start_hot_water(coordinator: LambdaCoordinator, address: int) -> None:
    """Send the documented immediate hot water command once."""
    if not await coordinator.async_write_once(address, 1):
        reason = coordinator.last_write_error
        detail = f": {reason}" if isinstance(reason, str) and reason else ""
        raise HomeAssistantError(
            f"Warmwasser konnte nicht gestartet werden (Modbus-Register {address}){detail}. "
            "Prüfe, ob die Regelung diesen Befehl unterstützt."
        )
    await coordinator.async_request_refresh()


class LambdaImmediateHotWaterButton(LambdaBaseEntity, ButtonEntity):
    """Start an immediate domestic hot water charge once."""

    _attr_icon = "mdi:water-boiler"

    def __init__(self, coordinator: LambdaCoordinator, entry_id: str, subindex: int) -> None:
        super().__init__(coordinator, entry_id, MODULE_BOILER, subindex, BOILER_IMMEDIATE_DHW)
        self._attr_name = (
            "Warmwasser jetzt aufheizen"
            if subindex == 0
            else f"Warmwasser {subindex + 1} jetzt aufheizen"
        )
        self._address = calc_register_address(INDEX_BOILER, subindex, BOILER_IMMEDIATE_DHW.number)
        self._boiler_start = calc_register_address(INDEX_BOILER, subindex, 0)

    @property
    def available(self) -> bool:
        """Use boiler data for availability; a command need not be readable."""
        return boiler_available(self.coordinator, self._boiler_start)

    async def async_press(self) -> None:
        """Request a single charge; never add the command to periodic writes."""
        await async_start_hot_water(self.coordinator, self._address)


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

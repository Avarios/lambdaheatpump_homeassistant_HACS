"""Lambda Heat Pump Home Assistant Integration."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import DOMAIN, PLATFORMS

if TYPE_CHECKING:
    from .coordinator import LambdaCoordinator
    from .modbus_client import LambdaModbusClient


@dataclass
class LambdaRuntimeData:
    """Resources owned by one configuration entry."""

    coordinator: LambdaCoordinator
    client: LambdaModbusClient


_LOGGER = logging.getLogger(__name__)


def _remove_obsolete_request_selects(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove old writable request entities after their replacement by sensors."""
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    for module, number in (("heatpump", 15), ("buffer", 5)):
        for subindex in range(5):
            unique_id = f"{entry.entry_id}_{module}_{subindex}_{number}"
            entity_id = registry.async_get_entity_id("select", DOMAIN, unique_id)
            if entity_id is not None:
                registry.async_remove(entity_id)


def _remove_obsolete_controls(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove controls replaced by read-only observations for this entry."""
    from homeassistant.helpers import entity_registry as er

    registry = er.async_get(hass)
    targets = (
        ("select", "heating_circuit", 12, (6,)),
        ("number", "heatpump", 5, (14, 16, 17, 18)),
        ("number", "buffer", 5, (4, 6, 7, 8, 9)),
        ("number", "heating_circuit", 12, (4, 5)),
        ("number", "ambient", 1, (2,)),
        ("number", "emanager", 1, (2,)),
    )
    for domain, module, count, numbers in targets:
        for subindex in range(count):
            for number in numbers:
                unique_id = f"{entry.entry_id}_{module}_{subindex}_{number}"
                entity_id = registry.async_get_entity_id(domain, DOMAIN, unique_id)
                if entity_id is not None:
                    registry.async_remove(entity_id)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Lambda Heat Pump from a config entry."""
    from .modbus_client import LambdaModbusClient
    from .coordinator import LambdaCoordinator

    config = {**entry.data, **entry.options}
    host: str = config[CONF_HOST]
    port: int = config[CONF_PORT]

    client = LambdaModbusClient(host, port)

    connected = await client.connect()
    if not connected:
        await client.disconnect()
        raise ConfigEntryNotReady(
            f"Could not connect to Lambda heat pump at {host}:{port}"
        )

    coordinator = LambdaCoordinator(hass, client, config, config_entry=entry)

    try:
        await coordinator.async_config_entry_first_refresh()
    except BaseException:
        await client.disconnect()
        raise

    entry.runtime_data = LambdaRuntimeData(coordinator, client)

    try:
        _remove_obsolete_request_selects(hass, entry)
        _remove_obsolete_controls(hass, entry)
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except BaseException:
        try:
            await coordinator.async_stop_refresh_task()
        finally:
            await client.disconnect()
        raise

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Lambda Heat Pump config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        try:
            await entry.runtime_data.coordinator.async_stop_refresh_task()
        finally:
            await entry.runtime_data.client.disconnect()

    return unload_ok

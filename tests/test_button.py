"""Tests for the documented one-shot domestic hot water command."""
import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.lambda_heat_pump.button import LambdaImmediateHotWaterButton, async_setup_entry
from custom_components.lambda_heat_pump.const import DOMAIN
from custom_components.lambda_heat_pump.coordinator import LambdaCoordinator


def test_button_setup_and_single_command():
    coordinator = MagicMock()
    coordinator.data = {2002: 500, 2102: 450}
    coordinator.last_update_success = True
    coordinator.async_write_once = AsyncMock(return_value=True)
    coordinator.async_request_refresh = AsyncMock()
    hass = MagicMock()
    hass.data = {DOMAIN: {"entry": {"coordinator": coordinator}}}
    entry = MagicMock(entry_id="entry", data={"num_boilers": 2}, options={})
    entry.runtime_data.coordinator = coordinator
    buttons = []
    asyncio.run(async_setup_entry(hass, entry, buttons.extend))
    assert len(buttons) == 2
    assert buttons[0]._attr_name == "Warmwasser jetzt aufheizen"
    assert buttons[0].available and buttons[1].available
    asyncio.run(buttons[1].async_press())
    coordinator.async_write_once.assert_awaited_once_with(2107, 1)
    coordinator.async_request_refresh.assert_awaited_once()


def test_button_available_when_boiler_readable_but_command_not_read():
    coordinator = MagicMock(data={2002: 500}, last_update_success=True)
    button = LambdaImmediateHotWaterButton(coordinator, "entry", 0)
    assert button.available


def test_button_unavailable_if_boiler_unreadable():
    coordinator = MagicMock(data={1004: 3500}, last_update_success=True)
    button = LambdaImmediateHotWaterButton(coordinator, "entry", 0)
    assert not button.available


def test_button_unavailable_when_update_fails():
    coordinator = MagicMock(data={2002: 500}, last_update_success=False)
    button = LambdaImmediateHotWaterButton(coordinator, "entry", 0)
    assert not button.available


def test_button_raises_when_command_fails():
    coordinator = MagicMock()
    coordinator.async_write_once = AsyncMock(return_value=False)
    coordinator.async_request_refresh = AsyncMock()
    button = LambdaImmediateHotWaterButton(coordinator, "entry", 0)
    with pytest.raises(HomeAssistantError):
        asyncio.run(button.async_press())
    coordinator.async_request_refresh.assert_not_awaited()


def test_button_reports_modbus_response_reason():
    coordinator = MagicMock()
    coordinator.async_write_once = AsyncMock(return_value=False)
    coordinator.last_write_error = "Modbus-Fehler 2: Registeradresse nicht verfügbar"
    button = LambdaImmediateHotWaterButton(coordinator, "entry", 0)
    with pytest.raises(HomeAssistantError, match="Modbus-Fehler 2"):
        asyncio.run(button.async_press())


def test_one_shot_never_enters_periodic_write_store():
    client = MagicMock()
    client.write_registers = AsyncMock(return_value=True)
    coordinator = LambdaCoordinator(MagicMock(), client, {})
    assert asyncio.run(coordinator.async_write_once(2007, 1))
    client.write_registers.assert_awaited_once_with(2007, [1])
    assert coordinator._active_writes == {}
    assert coordinator._refresh_task is None

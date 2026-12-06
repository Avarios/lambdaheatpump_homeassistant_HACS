"""Tests for the momentary voice-assistant trigger."""
import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.lambda_heat_pump.switch import LambdaHotWaterTriggerSwitch, async_setup_entry
from custom_components.lambda_heat_pump.const import DOMAIN


def make_switch():
    coordinator = MagicMock()
    coordinator.data = {2002: 500}
    coordinator.last_update_success = True
    coordinator.async_write_once = AsyncMock(return_value=True)
    coordinator.async_request_refresh = AsyncMock()
    entity = LambdaHotWaterTriggerSwitch(coordinator, "entry", 0)
    entity.async_write_ha_state = MagicMock()
    return entity, coordinator


@pytest.mark.asyncio
async def test_on_sends_one_request_then_returns_off():
    entity, coordinator = make_switch()
    assert entity.available
    await entity.async_turn_on()
    coordinator.async_write_once.assert_awaited_once_with(2007, 1)
    coordinator.async_request_refresh.assert_awaited_once()
    assert entity._attr_is_on is False
    assert entity.async_write_ha_state.call_count == 2


@pytest.mark.asyncio
async def test_write_failure_resets_and_is_reported():
    entity, coordinator = make_switch()
    coordinator.async_write_once.return_value = False
    with pytest.raises(HomeAssistantError):
        await entity.async_turn_on()
    assert entity._attr_is_on is False
    coordinator.async_request_refresh.assert_not_awaited()


@pytest.mark.asyncio
async def test_turn_off_does_not_send_a_command():
    entity, coordinator = make_switch()
    await entity.async_turn_off()
    coordinator.async_write_once.assert_not_awaited()


@pytest.mark.asyncio
async def test_overlapping_on_requests_do_not_send_twice():
    entity, coordinator = make_switch()
    started, release = asyncio.Event(), asyncio.Event()
    async def write(address, value):
        started.set()
        await release.wait()
        return True
    coordinator.async_write_once.side_effect = write
    first = asyncio.create_task(entity.async_turn_on())
    await started.wait()
    await entity.async_turn_on()
    release.set()
    await first
    coordinator.async_write_once.assert_awaited_once_with(2007, 1)


@pytest.mark.asyncio
async def test_setup_creates_separate_switch_per_boiler():
    entity, coordinator = make_switch()
    hass = MagicMock()
    hass.data = {DOMAIN: {"entry": {"coordinator": coordinator}}}
    entry = MagicMock(entry_id="entry", data={"num_boilers": 2}, options={})
    entry.runtime_data.coordinator = coordinator
    switches = []
    await async_setup_entry(hass, entry, switches.extend)
    assert len(switches) == 2
    assert switches[0]._attr_unique_id != switches[1]._attr_unique_id
    assert switches[1]._address == 2107

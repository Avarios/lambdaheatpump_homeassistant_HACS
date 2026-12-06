"""Exercise availability transitions and cleanup with real Home Assistant classes."""
import asyncio
import logging
import tempfile
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.core import HomeAssistant
from custom_components.lambda_heat_pump.coordinator import LambdaCoordinator
from custom_components.lambda_heat_pump import async_unload_entry, LambdaRuntimeData


class Capture(logging.Handler):
    def __init__(self):
        super().__init__()
        self.messages = []

    def emit(self, record):
        self.messages.append((record.levelno, record.getMessage()))


async def main():
    with tempfile.TemporaryDirectory() as path:
        hass = HomeAssistant(path)
        client = MagicMock()
        client.is_connected = False
        client.read_registers = AsyncMock(return_value=None)
        client.disconnect = AsyncMock()
        coordinator = LambdaCoordinator(hass, client, {"num_heatpumps": 1})
        logger = logging.getLogger("custom_components.lambda_heat_pump.coordinator")
        capture = Capture()
        previous_level = logger.level
        logger.setLevel(logging.INFO)
        logger.addHandler(capture)
        try:
            await coordinator.async_refresh()
            assert not coordinator.last_update_success
            await coordinator.async_refresh()
            client.is_connected = True
            async def read(address, count):
                return [0] * count
            client.read_registers.side_effect = read
            await coordinator.async_refresh()
            assert coordinator.last_update_success
            info = [message for level, message in capture.messages if level == logging.INFO]
            assert len(info) == 2, info
            assert "unavailable" in info[0].lower(), info
            assert "recover" in info[1].lower(), info
        finally:
            logger.removeHandler(capture)
            logger.setLevel(previous_level)

        started, cleaned = asyncio.Event(), asyncio.Event()
        async def active_write():
            started.set()
            try:
                await asyncio.Event().wait()
            finally:
                await asyncio.sleep(0)
                cleaned.set()
        task = asyncio.create_task(active_write())
        coordinator._refresh_task = task
        await started.wait()
        entry = MagicMock(runtime_data=LambdaRuntimeData(coordinator, client))
        mock_hass = MagicMock()
        mock_hass.config_entries.async_unload_platforms = AsyncMock(return_value=False)
        assert not await async_unload_entry(mock_hass, entry)
        assert not task.done()
        client.disconnect.assert_not_awaited()
        mock_hass.config_entries.async_unload_platforms.return_value = True
        assert await async_unload_entry(mock_hass, entry)
        assert task.done() and cleaned.is_set()
        client.disconnect.assert_awaited_once()
        print("Home Assistant coordinator: availability transitions and unload cleanup passed")


if __name__ == "__main__":
    asyncio.run(main())

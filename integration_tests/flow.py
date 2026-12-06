"""Exercise duplicate detection and recovery using real Home Assistant flow classes."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.data_entry_flow import AbortFlow, FlowResultType
from custom_components.lambda_heat_pump.config_flow import LambdaHeatPumpConfigFlow

INPUT = {
    "host": "192.0.2.1", "port": 502, "num_heatpumps": 1,
    "num_heating_circuits": 2, "num_boilers": 1, "num_buffers": 1,
    "num_solar": 0, "enable_ambient": False, "enable_emanager": False,
}


async def main():
    flow = LambdaHeatPumpConfigFlow()
    flow.context = {"source": "user"}
    flow.hass = MagicMock()
    flow.hass.config_entries.async_entries.return_value = []
    with patch("custom_components.lambda_heat_pump.config_flow._test_connection", new=AsyncMock(side_effect=[False, True])):
        result = await flow.async_step_user(dict(INPUT))
        assert result["type"] is FlowResultType.FORM
        assert result["errors"] == {"base": "cannot_connect"}
        result = await flow.async_step_user(dict(INPUT))
        assert result["type"] is FlowResultType.CREATE_ENTRY
        assert result["data"] == INPUT
        assert flow.unique_id is None
    entry = SimpleNamespace(entry_id="existing", data=INPUT, options={}, unique_id="legacy")
    flow.hass.config_entries.async_entries.return_value = [entry]
    try:
        await flow.async_step_user(dict(INPUT))
    except AbortFlow as exc:
        assert exc.reason == "already_configured"
    else:
        raise AssertionError("duplicate entry was accepted")
    print("Real Home Assistant config flow: failure recovery and duplicate detection passed")


if __name__ == "__main__":
    asyncio.run(main())

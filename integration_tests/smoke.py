"""Smoke-test real Home Assistant classes against a local Modbus simulator.

Run in an environment containing Home Assistant 2026.12 and pymodbus 3.13.1.
"""
import asyncio
import tempfile
from types import SimpleNamespace

from homeassistant.core import HomeAssistant
from pymodbus.server import ModbusTcpServer
from pymodbus.simulator import DataType, SimData, SimDevice

from custom_components.lambda_heat_pump.const import DOMAIN
from custom_components.lambda_heat_pump.coordinator import LambdaCoordinator
from custom_components.lambda_heat_pump.modbus_client import LambdaModbusClient
from custom_components.lambda_heat_pump import binary_sensor, number, select, sensor


async def main():
    server = ModbusTcpServer(
        SimDevice(1, simdata=SimData(0, count=2000, values=0, datatype=DataType.REGISTERS)),
        address=("127.0.0.1", 0),
    )
    await server.serve_forever(background=True)
    port = server.transport.sockets[0].getsockname()[1]
    client = LambdaModbusClient("127.0.0.1", port)
    try:
        assert await client.connect()
        assert await client.write_registers(1004, [0xFF9C])
        with tempfile.TemporaryDirectory() as path:
            hass = HomeAssistant(path)
            config = {"num_heatpumps": 1}
            coordinator = LambdaCoordinator(hass, client, config)
            coordinator.async_set_updated_data(await coordinator._async_update_data())
            hass.data[DOMAIN] = {"test": {"coordinator": coordinator, "client": client}}
            entry = SimpleNamespace(entry_id="test", data=config, options={})
            entities = []
            await sensor.async_setup_entry(hass, entry, entities.extend)
            temperature = next(entity for entity in entities if entity._register_def.name == "t_flow")
            assert temperature.coordinator is coordinator
            assert temperature.available
            assert temperature.native_value == -1.0
            assert temperature.device_info.manufacturer == "Lambda"
            for platform in (binary_sensor, number, select):
                others = []
                await platform.async_setup_entry(hass, entry, others.extend)
                assert others
                assert all(entity.coordinator is coordinator for entity in others)
            print(f"Home Assistant + Modbus: {len(entities)} sensors created; temperature {temperature.native_value} °C")
    finally:
        await client.disconnect()
        await server.shutdown()


if __name__ == "__main__":
    asyncio.run(main())

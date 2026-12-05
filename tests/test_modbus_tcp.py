"""Exercise the client over a real local Modbus TCP connection."""
import pytest
from pymodbus.server import ModbusTcpServer
from pymodbus.simulator import DataType, SimData, SimDevice

from custom_components.lambda_heat_pump.modbus_client import LambdaModbusClient


@pytest.mark.asyncio
async def test_real_tcp_read_and_write():
    device = SimDevice(1, simdata=SimData(0, count=2000, values=0, datatype=DataType.REGISTERS))
    server = ModbusTcpServer(device, address=("127.0.0.1", 0))
    await server.serve_forever(background=True)
    port = server.transport.sockets[0].getsockname()[1]
    client = LambdaModbusClient("127.0.0.1", port)
    try:
        assert await client.connect()
        assert await client.write_registers(1004, [0xFF9C, 42])
        assert await client.read_registers(1004, 2) == [0xFF9C, 42]
    finally:
        await client.disconnect()
        await server.shutdown()


@pytest.mark.asyncio
async def test_boiler_with_missing_register_does_not_block_heat_pump():
    from custom_components.lambda_heat_pump.coordinator import LambdaCoordinator

    device = SimDevice(1, simdata=[
        SimData(0, count=1100, values=0, datatype=DataType.REGISTERS),
        SimData(2000, count=3, values=0, datatype=DataType.REGISTERS),
        SimData(2004, count=2, values=0, datatype=DataType.REGISTERS),
        SimData(2050, count=1, values=0, datatype=DataType.REGISTERS),
    ])
    server = ModbusTcpServer(device, address=("127.0.0.1", 0))
    await server.serve_forever(background=True)
    port = server.transport.sockets[0].getsockname()[1]
    client = LambdaModbusClient("127.0.0.1", port)
    try:
        assert await client.connect()
        coordinator = LambdaCoordinator(None, client, {"num_heatpumps": 1, "num_boilers": 1})
        data = await coordinator._async_update_data()
        assert 1004 in data
        assert 2000 in data and 2004 in data
        assert 2003 not in data
        assert client.is_connected
        assert 2003 in coordinator._unsupported_addresses
        # A controller that does not support the command rejects the write;
        # the connection remains usable and no periodic retry is scheduled.
        assert not await coordinator.async_write_once(2007, 1)
        assert client.last_write_error == "Modbus-Fehler 2: Registeradresse nicht verfügbar"
        assert client.is_connected
        assert not coordinator._active_writes
    finally:
        await client.disconnect()
        await server.shutdown()

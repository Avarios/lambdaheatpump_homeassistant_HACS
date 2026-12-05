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

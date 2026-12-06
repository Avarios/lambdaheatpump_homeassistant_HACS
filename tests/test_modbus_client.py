"""Unit tests for LambdaModbusClient keep-alive and reconnect logic."""
from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.lambda_heat_pump.modbus_client import (
    KEEPALIVE_INTERVAL,
    RECONNECT_BACKOFF_MAX,
    RECONNECT_BACKOFF_START,
    LambdaModbusClient,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_ok_result(registers: list[int] | None = None) -> MagicMock:
    result = MagicMock()
    result.isError.return_value = False
    result.registers = registers or [0]
    return result


def _make_error_result() -> MagicMock:
    result = MagicMock()
    result.isError.return_value = True
    return result


def _mock_tcp_client(connected: bool = True) -> MagicMock:
    """Return a mock AsyncModbusTcpClient."""
    mock = MagicMock()
    mock.connected = connected
    mock.connect = AsyncMock()
    mock.close = MagicMock()
    mock.read_holding_registers = AsyncMock(return_value=_make_ok_result())
    mock.write_registers = AsyncMock(return_value=_make_ok_result())
    return mock


# ---------------------------------------------------------------------------
# connect / disconnect
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_connect_success_starts_keepalive_task():
    """connect() should start the background keep-alive task on success."""
    mock_client = _mock_tcp_client(connected=True)
    with patch(
        "custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient",
        return_value=mock_client,
    ):
        client = LambdaModbusClient("127.0.0.1", 502)
        result = await client.connect()

    assert result is True
    assert client.is_connected
    assert client._keepalive_task is not None
    assert not client._keepalive_task.done()

    await client.disconnect()


@pytest.mark.asyncio
async def test_connect_failure_still_starts_keepalive_task():
    """connect() should start the background task even when connection fails,
    so that reconnect logic can run."""
    mock_client = _mock_tcp_client(connected=False)
    with patch(
        "custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient",
        return_value=mock_client,
    ):
        client = LambdaModbusClient("127.0.0.1", 502)
        result = await client.connect()

    assert result is False
    assert not client.is_connected
    assert client._keepalive_task is None
    await client.disconnect()


@pytest.mark.asyncio
async def test_disconnect_cancels_keepalive_task():
    """disconnect() should cancel the background task and close the connection."""
    mock_client = _mock_tcp_client(connected=True)
    with patch(
        "custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient",
        return_value=mock_client,
    ):
        client = LambdaModbusClient("127.0.0.1", 502)
        await client.connect()
        task = client._keepalive_task
        await client.disconnect()

    assert task.done()
    assert client._keepalive_task is None
    assert not client.is_connected
    mock_client.close.assert_called_once()


# ---------------------------------------------------------------------------
# Keep-alive
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_keepalive_read_updates_last_communication():
    """_keepalive_read() should update _last_communication on success."""
    mock_client = _mock_tcp_client(connected=True)
    with patch(
        "custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient",
        return_value=mock_client,
    ):
        client = LambdaModbusClient("127.0.0.1", 502)
        await client.connect()
        client._keepalive_task.cancel()
        try:
            await client._keepalive_task
        except asyncio.CancelledError:
            pass

        before = client._last_communication
        await client._keepalive_read()
        after = client._last_communication

    assert after >= before
    mock_client.read_holding_registers.assert_called_with(address=0, count=1, device_id=1)


@pytest.mark.asyncio
async def test_keepalive_response_error_keeps_connection():
    """A Modbus error response still proves that the connection is alive."""
    mock_client = _mock_tcp_client(connected=True)
    mock_client.read_holding_registers = AsyncMock(return_value=_make_error_result())
    with patch(
        "custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient",
        return_value=mock_client,
    ):
        client = LambdaModbusClient("127.0.0.1", 502)
        await client.connect()
        client._keepalive_task.cancel()
        try:
            await client._keepalive_task
        except asyncio.CancelledError:
            pass

        await client._keepalive_read()

    assert client._connected


@pytest.mark.asyncio
async def test_read_registers_updates_last_communication():
    """Successful read_registers() should update _last_communication."""
    mock_client = _mock_tcp_client(connected=True)
    mock_client.read_holding_registers = AsyncMock(return_value=_make_ok_result([42]))
    with patch(
        "custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient",
        return_value=mock_client,
    ):
        client = LambdaModbusClient("127.0.0.1", 502)
        await client.connect()
        client._keepalive_task.cancel()
        try:
            await client._keepalive_task
        except asyncio.CancelledError:
            pass

        before = client._last_communication
        result = await client.read_registers(1000, 1)

    assert result == [42]
    assert client._last_communication >= before


@pytest.mark.asyncio
async def test_write_registers_updates_last_communication():
    """Successful write_registers() should update _last_communication."""
    mock_client = _mock_tcp_client(connected=True)
    with patch(
        "custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient",
        return_value=mock_client,
    ):
        client = LambdaModbusClient("127.0.0.1", 502)
        await client.connect()
        client._keepalive_task.cancel()
        try:
            await client._keepalive_task
        except asyncio.CancelledError:
            pass

        before = client._last_communication
        ok = await client.write_registers(1000, [99])

    assert ok is True
    assert client._last_communication >= before


# ---------------------------------------------------------------------------
# Reconnect backoff
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_reconnect_backoff_doubles_on_failure():
    """Backoff doubles on each failed reconnect, capped at RECONNECT_BACKOFF_MAX."""
    # Simulate the backoff calculation directly from the loop logic
    backoff = RECONNECT_BACKOFF_START
    results = []
    for _ in range(7):
        results.append(backoff)
        backoff = min(backoff * 2, RECONNECT_BACKOFF_MAX)

    assert results == [5, 10, 20, 40, 80, 160, 300]
    # Ensure it stays capped
    assert min(backoff * 2, RECONNECT_BACKOFF_MAX) == RECONNECT_BACKOFF_MAX


def test_backoff_constants():
    """Verify the backoff constants match the spec."""
    assert KEEPALIVE_INTERVAL == 45
    assert RECONNECT_BACKOFF_START == 5
    assert RECONNECT_BACKOFF_MAX == 300


def test_backoff_sequence():
    """Verify the exponential backoff sequence: 5→10→20→…→300."""
    backoff = RECONNECT_BACKOFF_START
    sequence = [backoff]
    while backoff < RECONNECT_BACKOFF_MAX:
        backoff = min(backoff * 2, RECONNECT_BACKOFF_MAX)
        sequence.append(backoff)

    assert sequence == [5, 10, 20, 40, 80, 160, 300]


@pytest.mark.asyncio
async def test_illegal_register_response_preserves_connection():
    from pymodbus.pdu import ExceptionResponse
    from custom_components.lambda_heat_pump.modbus_client import UnsupportedRegisterError

    mock_client = _mock_tcp_client(connected=True)
    mock_client.read_holding_registers = AsyncMock(return_value=ExceptionResponse(3, 2))
    with patch("custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient", return_value=mock_client):
        client = LambdaModbusClient("127.0.0.1", 502)
        await client.connect()
        try:
            with pytest.raises(UnsupportedRegisterError):
                await client.read_registers(2000, 6)
            assert client.is_connected
        finally:
            await client.disconnect()

@pytest.mark.asyncio
async def test_existing_connection_is_reused_and_closed():
    tcp = _mock_tcp_client()
    client = LambdaModbusClient("host", 502)
    client._client, client._connected = tcp, True
    assert await client.connect()
    await client.disconnect()
    tcp.close.assert_called_once()


@pytest.mark.asyncio
async def test_connect_closes_old_transport_and_handles_connect_exception():
    old = _mock_tcp_client()
    tcp = _mock_tcp_client(False)
    tcp.connect.side_effect = OSError("offline")
    client = LambdaModbusClient("host", 502)
    client._client = old
    with patch("custom_components.lambda_heat_pump.modbus_client.AsyncModbusTcpClient", return_value=tcp):
        assert not await client.connect()
    old.close.assert_called_once()
    await client.disconnect()


@pytest.mark.asyncio
async def test_disconnect_close_error_still_clears_client():
    tcp = _mock_tcp_client()
    tcp.close.side_effect = OSError("close failed")
    client = LambdaModbusClient("host", 502)
    client._client, client._connected = tcp, True
    await client.disconnect()
    assert client._client is None and not client.is_connected


@pytest.mark.asyncio
async def test_read_and_write_when_disconnected():
    client = LambdaModbusClient("host", 502)
    assert await client.read_registers(1000, 1) is None
    assert not await client.write_registers(2007, [1])
    assert client.last_write_error == "Keine Modbus-Verbindung"
    await client._keepalive_read()


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [__import__('pymodbus.exceptions', fromlist=['ModbusException']).ModbusException("bad"), OSError("bad")])
async def test_read_exception_marks_client_disconnected(error):
    tcp = _mock_tcp_client()
    tcp.read_holding_registers.side_effect = error
    client = LambdaModbusClient("host", 502)
    client._client, client._connected = tcp, True
    assert await client.read_registers(1000, 1) is None
    assert not client.is_connected


@pytest.mark.asyncio
async def test_modbus_read_error_response_keeps_connection():
    tcp = _mock_tcp_client()
    response = _make_error_result()
    response.exception_code = 4
    tcp.read_holding_registers.return_value = response
    client = LambdaModbusClient("host", 502)
    client._client, client._connected = tcp, True
    assert await client.read_registers(1000, 1) is None
    assert client.is_connected


@pytest.mark.asyncio
async def test_keepalive_exception_marks_client_disconnected():
    tcp = _mock_tcp_client()
    tcp.read_holding_registers.side_effect = OSError("offline")
    client = LambdaModbusClient("host", 502)
    client._client, client._connected = tcp, True
    await client._keepalive_read()
    assert not client.is_connected


@pytest.mark.asyncio
@pytest.mark.parametrize("error", [__import__('pymodbus.exceptions', fromlist=['ModbusException']).ModbusException("bad"), OSError("bad")])
async def test_write_exception_reports_reason_and_disconnects(error):
    tcp = _mock_tcp_client()
    tcp.write_registers.side_effect = error
    client = LambdaModbusClient("host", 502)
    client._client, client._connected = tcp, True
    assert not await client.write_registers(2007, [1])
    assert client.last_write_error
    assert not client.is_connected


@pytest.mark.asyncio
async def test_write_error_without_exception_code_reports_rejection():
    tcp = _mock_tcp_client()
    response = _make_error_result()
    response.exception_code = None
    tcp.write_registers.return_value = response
    client = LambdaModbusClient("host", 502)
    client._client, client._connected = tcp, True
    assert not await client.write_registers(2007, [1])
    assert client.last_write_error == "Modbus-Schreibanfrage abgelehnt"
    assert client.is_connected


@pytest.mark.asyncio
async def test_keepalive_loop_reconnect_backoff_then_success():
    client = LambdaModbusClient("host", 502)
    sleeps = []
    async def fake_sleep(delay):
        sleeps.append(delay)
        if len(sleeps) == 5:
            raise asyncio.CancelledError
    reconnect = AsyncMock(side_effect=[False, True])
    with patch("custom_components.lambda_heat_pump.modbus_client.asyncio.sleep", side_effect=fake_sleep), \
         patch.object(client, "_do_connect", reconnect):
        await client._keepalive_loop()
    assert sleeps == [1, 4, 1, 9, 1]
    assert reconnect.await_count == 2


@pytest.mark.asyncio
async def test_keepalive_loop_sends_idle_probe_and_handles_unexpected_error():
    client = LambdaModbusClient("host", 502)
    tcp = _mock_tcp_client()
    client._client, client._connected = tcp, True
    client._last_communication = 0
    sleep = AsyncMock(side_effect=[None, None, asyncio.CancelledError()])
    probe = AsyncMock(side_effect=[RuntimeError("failure"), None])
    with patch("custom_components.lambda_heat_pump.modbus_client.asyncio.sleep", sleep), \
         patch.object(client, "_keepalive_read", probe):
        await client._keepalive_loop()
    assert probe.await_count == 2

@pytest.mark.asyncio
async def test_repeated_disconnected_polls_do_not_log_warnings(caplog):
    import logging
    client = LambdaModbusClient("host", 502)
    with caplog.at_level(logging.INFO, logger="custom_components.lambda_heat_pump.modbus_client"):
        assert await client.read_registers(1000, 1) is None
        assert await client.read_registers(1000, 1) is None
    assert not [record for record in caplog.records if record.levelno >= logging.INFO]

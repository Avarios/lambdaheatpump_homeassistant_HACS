"""Test configuration: stub out homeassistant modules so unit tests can run
without a full HA installation."""
from __future__ import annotations

import sys
import types


def _make_stub(*names: str) -> None:
    """Create empty stub modules for the given dotted names."""
    for name in names:
        parts = name.split(".")
        for i in range(1, len(parts) + 1):
            mod_name = ".".join(parts[:i])
            if mod_name not in sys.modules:
                sys.modules[mod_name] = types.ModuleType(mod_name)


_make_stub(
    "homeassistant",
    "homeassistant.config_entries",
    "homeassistant.const",
    "homeassistant.core",
    "homeassistant.exceptions",
    "homeassistant.helpers",
    "homeassistant.helpers.update_coordinator",
    "homeassistant.helpers.device_registry",
    "homeassistant.helpers.entity_registry",
    "homeassistant.components",
    "homeassistant.components.sensor",
    "homeassistant.components.binary_sensor",
    "homeassistant.components.button",
    "homeassistant.components.number",
    "homeassistant.components.select",
    "homeassistant.components.switch",
)

# Provide minimal stubs for symbols used in __init__.py / const.py
ha = sys.modules["homeassistant"]
ce = sys.modules["homeassistant.config_entries"]
ce.ConfigEntry = object  # type: ignore[attr-defined]

const = sys.modules["homeassistant.const"]
const.CONF_HOST = "host"  # type: ignore[attr-defined]
const.CONF_PORT = "port"  # type: ignore[attr-defined]

core = sys.modules["homeassistant.core"]
core.HomeAssistant = object  # type: ignore[attr-defined]
core.callback = lambda f: f  # type: ignore[attr-defined]

exc = sys.modules["homeassistant.exceptions"]
exc.HomeAssistantError = Exception
exc.ConfigEntryNotReady = Exception  # type: ignore[attr-defined]
sys.modules["homeassistant.components.button"].ButtonEntity = type("ButtonEntity", (), {})
sys.modules["homeassistant.components.switch"].SwitchEntity = type("SwitchEntity", (), {})

# DeviceInfo stub
dr = sys.modules["homeassistant.helpers.device_registry"]


class _DeviceInfo(dict):
    """Minimal DeviceInfo stub that stores kwargs as a dict."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)


dr.DeviceInfo = _DeviceInfo  # type: ignore[attr-defined]

from unittest.mock import MagicMock
sys.modules["homeassistant.helpers.entity_registry"].async_get = MagicMock()
sys.modules["homeassistant.helpers.entity_registry"].async_get.return_value.async_get_entity_id.return_value = None

# Coordinator reports reachability transitions using the Home Assistant exception.
sys.modules["homeassistant.helpers.update_coordinator"].UpdateFailedUnreachable = type("UpdateFailedUnreachable", (Exception,), {})

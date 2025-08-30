"""
Domain entities for Owlnest.

This module contains the core business entities
for Tuya device management and home automation.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class DeviceType(str, Enum):
    """Device type enumeration."""

    LIGHT = "light"
    SWITCH = "switch"
    PLUG = "plug"
    SENSOR = "sensor"
    THERMOSTAT = "thermostat"
    CAMERA = "camera"
    LOCK = "lock"
    CURTAIN = "curtain"
    FAN = "fan"
    VACUUM = "vacuum"


class DeviceStatus(str, Enum):
    """Device status enumeration."""

    ONLINE = "online"
    OFFLINE = "offline"
    UNKNOWN = "unknown"


@dataclass
class DeviceFunction:
    """Function available on a device."""

    code: str
    name: str
    type: str
    values: Optional[Dict[str, Any]] = None
    description: Optional[str] = None


@dataclass
class DeviceState:
    """Current state of a device."""

    device_id: str
    timestamp: Optional[datetime]
    status: Optional[DeviceStatus]
    properties: Dict[str, Any] = field(default_factory=dict)

    def get_property(self, key: str, default: Any = None) -> Any:
        """Get a property value."""
        return self.properties.get(key, default)

    def is_online(self) -> bool:
        """Check if device is online."""
        return self.status == DeviceStatus.ONLINE


@dataclass
class TuyaDevice:
    """Core Tuya device entity."""

    device_id: str
    name: str
    device_type: DeviceType
    category: str
    ip_address: Optional[str] = None
    local_key: Optional[str] = None
    functions: List[DeviceFunction] = None
    current_state: Optional[DeviceState] = None

    def __post_init__(self):
        if self.functions is None:
            self.functions = []

    def add_function(self, function: DeviceFunction):
        """Add a function to the device."""
        self.functions.append(function)

    def get_function(self, code: str) -> Optional[DeviceFunction]:
        """Get a function by its code."""
        for func in self.functions:
            if func.code == code:
                return func
        return None

    def update_state(self, state: DeviceState):
        """Update the device's current state."""
        self.current_state = state

    def is_online(self) -> bool:
        """Check if device is currently online."""
        return self.current_state and self.current_state.is_online()

    def dict(self) -> Dict[str, Any]:
        """Convert device to dictionary."""
        return {
            "device_id": self.device_id,
            "name": self.name,
            "device_type": self.device_type.value,
            "category": self.category,
            "ip_address": self.ip_address,
            "local_key": self.local_key,
            "functions": [f.__dict__ for f in self.functions],
            "current_state": (
                self.current_state.__dict__ if self.current_state else None
            ),
        }


@dataclass
class DeviceCommand:
    """Command to control a device."""

    device_id: str
    function_code: str
    value: Any
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

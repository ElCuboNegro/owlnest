"""
Infrastructure adapters for Owlnest.

This module provides concrete implementations of domain ports
for external dependencies like file systems and console output.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..domain.entities import DeviceCommand, DeviceState, TuyaDevice
from ..domain.ports import (
    DeviceControlService,
    DeviceRepository,
    LoggingService,
    MCPToolProvider,
    NotificationService,
)


class FileBasedDeviceRepository(DeviceRepository):
    """File-based implementation of DeviceRepository."""

    def __init__(self, data_file: str = "devices.json"):
        self.data_file = Path(data_file)
        self._devices: Dict[str, TuyaDevice] = {}
        self._load_devices()

    def _load_devices(self):
        """Load devices from file."""
        if self.data_file.exists():
            try:
                with open(self.data_file, "r") as f:
                    data = json.load(f)
                    for device_data in data.get("devices", []):
                        device = TuyaDevice(**device_data)
                        self._devices[device.device_id] = device
            except Exception as e:
                logging.error(f"Failed to load devices: {e}")

    def _save_devices(self):
        """Save devices to file."""
        try:
            data = {"devices": [device.dict() for device in self._devices.values()]}
            with open(self.data_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logging.error(f"Failed to save devices: {e}")

    async def save_device(self, device: TuyaDevice) -> bool:
        """Save a device to the repository."""
        try:
            self._devices[device.device_id] = device
            self._save_devices()
            return True
        except Exception as e:
            logging.error(f"Failed to save device: {e}")
            return False

    async def get_device(self, device_id: str) -> Optional[TuyaDevice]:
        """Get a device by ID."""
        return self._devices.get(device_id)

    async def get_all_devices(self) -> List[TuyaDevice]:
        """Get all devices."""
        return list(self._devices.values())

    async def delete_device(self, device_id: str) -> bool:
        """Delete a device."""
        try:
            if device_id in self._devices:
                del self._devices[device_id]
                self._save_devices()
                return True
            return False
        except Exception as e:
            logging.error(f"Failed to delete device: {e}")
            return False

    async def update_device(self, device: TuyaDevice) -> bool:
        """Update a device."""
        return await self.save_device(device)


class TuyaDeviceControlService(DeviceControlService):
    """Tuya IoT Platform implementation of DeviceControlService."""

    def __init__(self, access_id: str, access_key: str, endpoint: str):
        self.access_id = access_id
        self.access_key = access_key
        self.endpoint = endpoint
        self.logger = logging.getLogger(__name__)

    async def execute_command(self, command: DeviceCommand) -> bool:
        """Execute a device command."""
        try:
            # TODO: Implement actual Tuya IoT Platform integration
            self.logger.info(
                f"Executing command: {command.function_code} on device {command.device_id}"
            )
            # Placeholder implementation
            return True
        except Exception as e:
            self.logger.error(f"Failed to execute command: {e}")
            return False

    async def get_device_status(self, device_id: str) -> Optional[DeviceState]:
        """Get current status of a device."""
        try:
            # TODO: Implement actual Tuya IoT Platform integration
            self.logger.info(f"Getting status for device: {device_id}")
            # Placeholder implementation
            return DeviceState(
                device_id=device_id,
                timestamp=None,
                status=None,
                properties={},
            )
        except Exception as e:
            self.logger.error(f"Failed to get device status: {e}")
            return None

    async def discover_devices(self, timeout: int = 30) -> List[TuyaDevice]:
        """Discover new devices on the network."""
        try:
            # TODO: Implement actual Tuya IoT Platform integration
            self.logger.info(f"Discovering devices with timeout: {timeout}")
            # Placeholder implementation
            return []

        except Exception as e:
            self.logger.error(f"Failed to discover devices: {e}")
            return []


class ConsoleNotificationService(NotificationService):
    """Console-based implementation of NotificationService."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def send_notification(self, message: str, level: str = "info") -> bool:
        """Send a notification to console."""
        try:
            if level == "error":
                self.logger.error(message)
            elif level == "warning":
                self.logger.warning(message)
            else:
                self.logger.info(message)
            return True
        except Exception as e:
            logging.error(f"Failed to send notification: {e}")
            return False

    async def send_device_status_update(
        self, device_id: str, status: DeviceState
    ) -> bool:
        """Send device status update notification."""
        message = f"Device {device_id} status: {status.status.value}"
        return await self.send_notification(message, "info")


class FileBasedLoggingService(LoggingService):
    """File-based implementation of LoggingService."""

    def __init__(self, log_file: str = "owlnest.log"):
        self.log_file = Path(log_file)
        self.logger = logging.getLogger(__name__)
        self._setup_logging()

    def _setup_logging(self):
        """Setup file logging."""
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            handlers=[logging.FileHandler(self.log_file), logging.StreamHandler()],
        )

    async def log_device_command(self, command: DeviceCommand, success: bool) -> None:
        """Log a device command execution."""
        status = "SUCCESS" if success else "FAILED"
        message = (
            f"Device command {status}: {command.device_id} -> {command.function_code}"
        )
        self.logger.info(message)

    async def log_device_discovery(self, devices: List[TuyaDevice]) -> None:
        """Log device discovery results."""
        message = f"Device discovery: found {len(devices)} devices"
        self.logger.info(message)

    async def log_error(self, error: Exception, context: str = "") -> None:
        """Log an error."""
        message = f"Error in {context}: {str(error)}" if context else str(error)
        self.logger.error(message, exc_info=True)

    async def log_device_status(self, device_id: str, status: Dict[str, Any]) -> None:
        """Log device status."""
        message = f"Device {device_id} status: {status}"
        self.logger.info(message)

    async def log_insights_generation(self, insights: Dict[str, Any]) -> None:
        """Log insights generation."""
        message = f"Generated insights: {insights}"
        self.logger.info(message)

    async def log_optimization_suggestions(
        self, device_id: str, optimization: Dict[str, Any]
    ) -> None:
        """Log optimization suggestions."""
        message = f"Device {device_id} optimization suggestions: {optimization}"
        self.logger.info(message)


class MCPToolProviderAdapter(MCPToolProvider):
    """Adapter implementation of MCPToolProvider."""

    def __init__(self, device_management_use_case):
        self.device_management = device_management_use_case

    async def list_available_tools(self) -> List[Dict[str, Any]]:
        """List all available MCP tools."""
        return [
            {
                "name": "list_devices",
                "description": "List all available devices",
                "parameters": {},
            },
            {
                "name": "control_device",
                "description": "Control a specific device",
                "parameters": {
                    "device_id": "string",
                    "function_code": "string",
                    "value": "any",
                },
            },
            {
                "name": "get_device_status",
                "description": "Get status of a specific device",
                "parameters": {"device_id": "string"},
            },
            {
                "name": "discover_devices",
                "description": "Discover new devices on the network",
                "parameters": {"timeout": "integer"},
            },
        ]

    async def execute_tool(
        self, tool_name: str, arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an MCP tool."""
        try:
            if tool_name == "list_devices":
                devices = await self.device_management.list_all_devices()
                return {
                    "success": True,
                    "result": [
                        {"id": d.device_id, "name": d.name, "type": d.device_type.value}
                        for d in devices
                    ],
                }

            elif tool_name == "control_device":
                command = DeviceCommand(
                    device_id=arguments["device_id"],
                    function_code=arguments["function_code"],
                    value=arguments["value"],
                )
                success = await self.device_management.control_device(command)
                return {"success": success}

            elif tool_name == "get_device_status":
                device = await self.device_management.get_device_details(
                    arguments["device_id"]
                )
                if device and device.current_state:
                    return {
                        "success": True,
                        "result": {
                            "status": device.current_state.status.value,
                            "properties": device.current_state.properties,
                        },
                    }
                return {
                    "success": False,
                    "error": "Device not found or no status available",
                }

            elif tool_name == "discover_devices":
                devices = await self.device_management.discover_new_devices(
                    arguments.get("timeout", 30)
                )
                return {
                    "success": True,
                    "result": [
                        {"id": d.device_id, "name": d.name, "type": d.device_type.value}
                        for d in devices
                    ],
                }

            else:
                return {
                    "success": False,
                    "error": f"Unknown tool: {tool_name}",
                }

        except Exception as e:
            return {
                "success": False,
                "error": f"Tool execution failed: {str(e)}",
            }

    async def get_tool_schema(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get the schema for a specific tool."""
        tools = await self.list_available_tools()
        for tool in tools:
            if tool["name"] == tool_name:
                return tool
        return None

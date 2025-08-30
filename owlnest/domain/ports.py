"""
Domain ports (interfaces) for Owlnest.

This module defines the abstract interfaces that external dependencies
must implement, following hexagonal architecture principles.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from .entities import DeviceCommand, DeviceState, TuyaDevice


class DeviceRepository(ABC):
    """Port for device data persistence."""

    @abstractmethod
    async def save_device(self, device: TuyaDevice) -> bool:
        """Save a device to the repository."""
        pass

    @abstractmethod
    async def get_device(self, device_id: str) -> Optional[TuyaDevice]:
        """Get a device by ID."""
        pass

    @abstractmethod
    async def get_all_devices(self) -> List[TuyaDevice]:
        """Get all devices."""
        pass

    @abstractmethod
    async def delete_device(self, device_id: str) -> bool:
        """Delete a device."""
        pass

    @abstractmethod
    async def update_device(self, device: TuyaDevice) -> bool:
        """Update a device."""
        pass


class DeviceControlService(ABC):
    """Port for device control operations."""

    @abstractmethod
    async def execute_command(self, command: DeviceCommand) -> bool:
        """Execute a device command."""
        pass

    @abstractmethod
    async def get_device_status(self, device_id: str) -> Optional[DeviceState]:
        """Get current status of a device."""
        pass

    @abstractmethod
    async def discover_devices(self, timeout: int = 30) -> List[TuyaDevice]:
        """Discover new devices on the network."""
        pass


class NotificationService(ABC):
    """Port for sending notifications."""

    @abstractmethod
    async def send_notification(self, message: str, level: str = "info") -> bool:
        """Send a notification."""
        pass

    @abstractmethod
    async def send_device_status_update(
        self, device_id: str, status: DeviceState
    ) -> bool:
        """Send device status update notification."""
        pass


class LoggingService(ABC):
    """Port for logging operations."""

    @abstractmethod
    async def log_device_command(self, command: DeviceCommand, success: bool) -> None:
        """Log a device command execution."""
        pass

    @abstractmethod
    async def log_device_discovery(self, devices: List[TuyaDevice]) -> None:
        """Log device discovery results."""
        pass

    @abstractmethod
    async def log_error(self, error: Exception, context: str = "") -> None:
        """Log an error."""
        pass

    @abstractmethod
    async def log_device_status(self, device_id: str, status: Dict[str, Any]) -> None:
        """Log device status."""
        pass

    @abstractmethod
    async def log_insights_generation(self, insights: Dict[str, Any]) -> None:
        """Log insights generation."""
        pass

    @abstractmethod
    async def log_optimization_suggestions(
        self, device_id: str, optimization: Dict[str, Any]
    ) -> None:
        """Log optimization suggestions."""
        pass


class MCPToolProvider(ABC):
    """Port for MCP tool functionality."""

    @abstractmethod
    async def list_available_tools(self) -> List[Dict[str, Any]]:
        """List all available MCP tools."""
        pass

    @abstractmethod
    async def execute_tool(
        self, tool_name: str, arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an MCP tool."""
        pass

    @abstractmethod
    async def get_tool_schema(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get the schema for a specific tool."""
        pass


class LLMService(ABC):
    """Port for LLM service operations."""

    @abstractmethod
    async def is_available(self) -> bool:
        """Check if the LLM service is available."""
        pass

    @abstractmethod
    async def get_insights(self, devices: List[TuyaDevice]) -> Dict[str, Any]:
        """Get AI-powered insights about devices."""
        pass

    @abstractmethod
    async def get_optimization_suggestions(self, device: TuyaDevice) -> Dict[str, Any]:
        """Get AI-powered optimization suggestions for a device."""
        pass


class NaturalLanguageProcessor(ABC):
    """Port for natural language processing."""

    @abstractmethod
    async def parse_command(self, user_input: str) -> Optional[DeviceCommand]:
        """Parse natural language input into a device command."""
        pass

    @abstractmethod
    async def understand_intent(self, user_input: str) -> Dict[str, Any]:
        """Understand the intent of user input."""
        pass

    @abstractmethod
    async def parse_complex_command(self, user_input: str) -> Dict[str, Any]:
        """Parse complex natural language commands."""
        pass

    @abstractmethod
    async def generate_command_suggestions(self, partial_input: str) -> List[str]:
        """Generate command suggestions based on partial input."""
        pass

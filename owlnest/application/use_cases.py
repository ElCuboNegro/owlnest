"""
Use cases for Owlnest.

This module contains the application logic that orchestrates
domain operations and coordinates between different ports.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from ..domain.entities import (
    DeviceCommand,
    TuyaDevice,
)
from ..domain.ports import (
    DeviceControlService,
    DeviceRepository,
    LLMService,
    LoggingService,
    NaturalLanguageProcessor,
    NotificationService,
)


class DeviceManagementUseCase:
    """Use case for device management operations."""

    def __init__(
        self,
        device_repo: DeviceRepository,
        device_control: DeviceControlService,
        notification_service: NotificationService,
        logging_service: LoggingService,
    ):
        self.device_repo = device_repo
        self.device_control = device_control
        self.notification_service = notification_service
        self.logging_service = logging_service

    async def list_all_devices(self) -> List[TuyaDevice]:
        """List all devices in the system."""
        try:
            devices = await self.device_repo.get_all_devices()
            await self.logging_service.log_device_discovery(devices)
            return devices
        except Exception as e:
            await self.logging_service.log_error(e, "list_all_devices")
            raise

    async def get_device_details(self, device_id: str) -> Optional[TuyaDevice]:
        """Get detailed information about a specific device."""
        try:
            device = await self.device_repo.get_device(device_id)
            if device:
                # Update device status
                status = await self.device_control.get_device_status(device_id)
                if status:
                    device.update_state(status)
                    await self.device_repo.save_device(device)
            return device
        except Exception as e:
            await self.logging_service.log_error(e, f"get_device_details:{device_id}")
            raise

    async def control_device(self, command: DeviceCommand) -> bool:
        """Control a device by executing a command."""
        try:
            # Execute the command
            success = await self.device_control.execute_command(command)

            # Log the operation
            await self.logging_service.log_device_command(command, success)

            # Send notification if successful
            if success:
                await self.notification_service.send_notification(
                    f"Device {command.device_id} command executed successfully", "info"
                )

            return success
        except Exception as e:
            await self.logging_service.log_error(
                e, f"control_device:{command.device_id}"
            )
            await self.notification_service.send_notification(
                f"Failed to control device {command.device_id}: {str(e)}", "error"
            )
            raise

    async def discover_new_devices(self, timeout: int = 30) -> List[TuyaDevice]:
        """Discover new devices on the network."""
        try:
            discovered_devices = await self.device_control.discover_devices(timeout)

            # Save new devices to repository
            for device in discovered_devices:
                await self.device_repo.save_device(device)

            # Log discovery results
            await self.logging_service.log_device_discovery(discovered_devices)

            # Send notification about discovery results
            await self.notification_service.send_notification(
                f"Discovered {len(discovered_devices)} new devices", "info"
            )

            return discovered_devices
        except Exception as e:
            await self.logging_service.log_error(e, "discover_new_devices")
            raise


class HomeAutomationUseCase:
    """Use case for home automation operations."""

    def __init__(
        self,
        device_repo: DeviceRepository,
        automation_engine: Any,  # Changed from AutomationEngine to Any as it's not used
        notification_service: NotificationService,
        logging_service: LoggingService,
    ):
        self.device_repo = device_repo
        self.automation_engine = automation_engine
        self.notification_service = notification_service
        self.logging_service = logging_service

    async def create_automation_rule(
        self,
        name: str,
        description: str,
        conditions: List[Dict[str, Any]],
        actions: List[DeviceCommand],
    ) -> Any:  # Changed from AutomationRule to Any as it's not used
        """Create a new automation rule."""
        try:
            rule = Any(  # Changed from AutomationRule to Any as it's not used
                rule_id=f"rule_{datetime.now().timestamp()}",
                name=name,
                description=description,
                conditions=conditions,
                actions=actions,
            )

            # TODO: Save rule to repository
            # await self.rule_repo.save_rule(rule)

            await self.notification_service.send_notification(
                f"Created automation rule: {name}", "info"
            )

            return rule
        except Exception as e:
            await self.logging_service.log_error(e, f"create_automation_rule:{name}")
            raise

    async def evaluate_automation_rules(self) -> List[DeviceCommand]:
        """Evaluate all automation rules and return actions to execute."""
        try:
            # Get current device states
            devices = await self.device_repo.get_all_devices()
            device_states = {}

            for device in devices:
                if device.current_state:
                    device_states[device.device_id] = device.current_state

            # Evaluate rules
            actions = await self.automation_engine.evaluate_rules(device_states)

            if actions:
                await self.notification_service.send_notification(
                    f"Automation triggered: {len(actions)} actions to execute", "info"
                )

            return actions
        except Exception as e:
            await self.logging_service.log_error(e, "evaluate_automation_rules")
            raise


class MCPIntegrationUseCase:
    """Use case for MCP integration operations."""

    def __init__(
        self,
        mcp_tool_provider: Any,  # Changed from MCPToolProvider to Any as it's not used
        device_management: DeviceManagementUseCase,
        logging_service: LoggingService,
    ):
        self.mcp_tool_provider = mcp_tool_provider
        self.device_management = device_management
        self.logging_service = logging_service

    async def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get all available MCP tools."""
        try:
            tools = await self.mcp_tool_provider.list_available_tools()
            return tools
        except Exception as e:
            await self.logging_service.log_error(e, "get_available_tools")
            raise

    async def execute_mcp_tool(
        self, tool_name: str, arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an MCP tool."""
        try:
            result = await self.mcp_tool_provider.execute_tool(tool_name, arguments)
            return result
        except Exception as e:
            await self.logging_service.log_error(e, f"execute_mcp_tool:{tool_name}")
            raise

    async def get_tool_schema(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get the schema for a specific MCP tool."""
        try:
            schema = await self.mcp_tool_provider.get_tool_schema(tool_name)
            return schema
        except Exception as e:
            await self.logging_service.log_error(e, f"get_tool_schema:{tool_name}")
            raise


class ConfigurationUseCase:
    """Use case for configuration management."""

    def __init__(
        self,
        config_service: Any,  # Changed from ConfigurationService to Any as it's not used
        notification_service: NotificationService,
        logging_service: LoggingService,
    ):
        self.config_service = config_service
        self.notification_service = notification_service
        self.logging_service = logging_service

    async def get_configuration(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        try:
            value = await self.config_service.get_config(key, default)
            return value
        except Exception as e:
            await self.logging_service.log_error(e, f"get_configuration:{key}")
            raise

    async def update_configuration(self, key: str, value: Any) -> bool:
        """Update a configuration value."""
        try:
            success = await self.config_service.set_config(key, value)

            if success:
                await self.notification_service.send_notification(
                    f"Configuration updated: {key}", "info"
                )

            return success
        except Exception as e:
            await self.logging_service.log_error(e, f"update_configuration:{key}")
            raise

    async def get_all_configuration(self) -> Dict[str, Any]:
        """Get all configuration values."""
        try:
            config = await self.config_service.get_all_config()
            return config
        except Exception as e:
            await self.logging_service.log_error(e, "get_all_configuration")
            raise


class LLMIntegrationUseCase:
    """Use case for LLM integration operations."""

    def __init__(
        self,
        llm_service: LLMService,
        natural_language_processor: NaturalLanguageProcessor,
        device_management: DeviceManagementUseCase,
        notification_service: NotificationService,
        logging_service: LoggingService,
    ):
        self.llm_service = llm_service
        self.natural_language_processor = natural_language_processor
        self.device_management = device_management
        self.notification_service = notification_service
        self.logging_service = logging_service

    async def process_natural_language_command(
        self, user_input: str
    ) -> Optional[DeviceCommand]:
        """Process natural language input and convert to device command."""
        try:
            if not await self.llm_service.is_available():
                await self.notification_service.send_notification(
                    "LLM service is not available", "warning"
                )
                return None

            command = await self.natural_language_processor.parse_command(user_input)
            if command:
                await self.notification_service.send_notification(
                    f"Parsed command: {command.function_code} for device {command.device_id}",
                    "info",
                )

            return command
        except Exception as e:
            await self.logging_service.log_error(
                e, f"process_natural_language_command:{user_input}"
            )
            raise

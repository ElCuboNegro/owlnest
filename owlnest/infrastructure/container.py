"""
Dependency injection container for Owlnest.

This module provides a container that wires up all the dependencies
following hexagonal architecture principles.
"""

from typing import Any, Dict

from ..application.use_cases import (
    DeviceManagementUseCase,
    LLMIntegrationUseCase,
)
from ..domain.ports import (
    DeviceControlService,
    DeviceRepository,
    LLMService,
    LoggingService,
    MCPToolProvider,
    NaturalLanguageProcessor,
    NotificationService,
)
from .adapters import (
    ConsoleNotificationService,
    FileBasedDeviceRepository,
    FileBasedLoggingService,
    MCPToolProviderAdapter,
    TuyaDeviceControlService,
)
from .llm_adapters import (
    MockLLMAdapter,
    MockNaturalLanguageProcessor,
    OllamaLLMAdapter,
    OllamaNaturalLanguageProcessor,
)


class OwlnestContainer:
    """Dependency injection container for Owlnest."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self._instances: Dict[str, Any] = {}

    def get_device_repository(self) -> DeviceRepository:
        """Get the device repository instance."""
        if "device_repository" not in self._instances:
            data_file = self.config.get("data_file", "devices.json")
            self._instances["device_repository"] = FileBasedDeviceRepository(data_file)
        return self._instances["device_repository"]

    def get_device_control_service(self) -> DeviceControlService:
        """Get the device control service instance."""
        if "device_control_service" not in self._instances:
            tuya_config = self.config.get("tuya", {})
            access_id = tuya_config.get("access_id", "")
            access_key = tuya_config.get("access_key", "")
            endpoint = tuya_config.get("endpoint", "")

            self._instances["device_control_service"] = TuyaDeviceControlService(
                access_id, access_key, endpoint
            )
        return self._instances["device_control_service"]

    def get_notification_service(self) -> NotificationService:
        """Get the notification service instance."""
        if "notification_service" not in self._instances:
            self._instances["notification_service"] = ConsoleNotificationService()
        return self._instances["notification_service"]

    def get_logging_service(self) -> LoggingService:
        """Get the logging service instance."""
        if "logging_service" not in self._instances:
            log_file = self.config.get("log_file", "owlnest.log")
            self._instances["logging_service"] = FileBasedLoggingService(log_file)
        return self._instances["logging_service"]

    def get_llm_service(self) -> LLMService:
        """Get the LLM service instance."""
        if "llm_service" not in self._instances:
            llm_config = self.config.get("llm", {})
            provider = llm_config.get("provider", "ollama")  # Default to ollama

            if provider == "ollama":
                self._instances["llm_service"] = OllamaLLMAdapter(self.config)
            else:
                self._instances["llm_service"] = MockLLMAdapter(self.config)

        return self._instances["llm_service"]

    def get_natural_language_processor(self) -> NaturalLanguageProcessor:
        """Get the natural language processor instance."""
        if "natural_language_processor" not in self._instances:
            llm_config = self.config.get("llm", {})
            provider = llm_config.get("provider", "ollama")  # Default to ollama

            if provider == "ollama":
                self._instances["natural_language_processor"] = (
                    OllamaNaturalLanguageProcessor(self.config)
                )
            else:
                self._instances["natural_language_processor"] = (
                    MockNaturalLanguageProcessor(self.config)
                )

        return self._instances["natural_language_processor"]

    def get_device_management_use_case(self) -> DeviceManagementUseCase:
        """Get the device management use case instance."""
        if "device_management_use_case" not in self._instances:
            self._instances["device_management_use_case"] = DeviceManagementUseCase(
                device_repo=self.get_device_repository(),
                device_control=self.get_device_control_service(),
                notification_service=self.get_notification_service(),
                logging_service=self.get_logging_service(),
            )
        return self._instances["device_management_use_case"]

    def get_mcp_tool_provider(self) -> MCPToolProvider:
        """Get the MCP tool provider instance."""
        if "mcp_tool_provider" not in self._instances:
            self._instances["mcp_tool_provider"] = MCPToolProviderAdapter(
                self.get_device_management_use_case()
            )
        return self._instances["mcp_tool_provider"]

    def get_llm_integration_use_case(self) -> LLMIntegrationUseCase:
        """Get the LLM integration use case instance."""
        if "llm_integration_use_case" not in self._instances:
            self._instances["llm_integration_use_case"] = LLMIntegrationUseCase(
                llm_service=self.get_llm_service(),
                natural_language_processor=self.get_natural_language_processor(),
                device_management=self.get_device_management_use_case(),
                notification_service=self.get_notification_service(),
                logging_service=self.get_logging_service(),
            )
        return self._instances["llm_integration_use_case"]


def create_container(config: Dict[str, Any]) -> OwlnestContainer:
    """Factory function to create a configured container."""
    return OwlnestContainer(config)

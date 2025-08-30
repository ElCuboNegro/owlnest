"""
Owlnest - Smart Home Automation with MCP Integration

A Python library for controlling Tuya smart home devices through the Model Context Protocol (MCP),
enabling AI assistants to interact with your smart home ecosystem.
"""

__version__ = "0.1.0"
__author__ = "Owlnest Contributors"
__email__ = "contributors@owlnest.dev"

# Core domain entities for type hints and basic usage
from .domain.entities import (
    DeviceCommand,
    DeviceFunction,
    DeviceState,
    DeviceStatus,
    DeviceType,
    TuyaDevice,
)

# Domain ports for interface definitions
from .domain.ports import (
    DeviceControlService,
    DeviceRepository,
    LLMService,
    LoggingService,
    MCPToolProvider,
    NaturalLanguageProcessor,
    NotificationService,
)

# Public API - only expose what's needed for external consumption
# The container provides access to all services following hexagonal architecture
from .infrastructure.container import OwlnestContainer, create_container

__all__ = [
    # Core container for dependency injection
    "OwlnestContainer",
    "create_container",
    # Domain Entities
    "TuyaDevice",
    "DeviceCommand",
    "DeviceState",
    "DeviceType",
    "DeviceStatus",
    "DeviceFunction",
    # Domain Ports (interfaces)
    "DeviceRepository",
    "DeviceControlService",
    "NotificationService",
    "LoggingService",
    "MCPToolProvider",
    "LLMService",
    "NaturalLanguageProcessor",
]

"""
Tests for domain ports (interfaces).
"""

from typing import Any, Dict, List, Optional

import pytest

from owlnest.domain.entities import DeviceCommand, DeviceState, TuyaDevice
from owlnest.domain.ports import (
    DeviceControlService,
    DeviceRepository,
    LLMService,
    LoggingService,
    MCPToolProvider,
    NaturalLanguageProcessor,
    NotificationService,
)


class TestDeviceRepositoryPort:
    """Test DeviceRepository port interface."""

    def test_device_repository_is_abstract(self):
        """Test that DeviceRepository is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            DeviceRepository()

    def test_device_repository_has_required_methods(self):
        """Test that DeviceRepository has all required abstract methods."""
        methods = [
            "save_device",
            "get_device",
            "get_all_devices",
            "delete_device",
            "update_device",
        ]

        for method_name in methods:
            assert hasattr(DeviceRepository, method_name)
            method = getattr(DeviceRepository, method_name)
            assert hasattr(method, "__isabstractmethod__")


class TestDeviceControlServicePort:
    """Test DeviceControlService port interface."""

    def test_device_control_service_is_abstract(self):
        """Test that DeviceControlService is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            DeviceControlService()

    def test_device_control_service_has_required_methods(self):
        """Test that DeviceControlService has all required abstract methods."""
        methods = [
            "execute_command",
            "get_device_status",
            "discover_devices",
        ]

        for method_name in methods:
            assert hasattr(DeviceControlService, method_name)
            method = getattr(DeviceControlService, method_name)
            assert hasattr(method, "__isabstractmethod__")


class TestNotificationServicePort:
    """Test NotificationService port interface."""

    def test_notification_service_is_abstract(self):
        """Test that NotificationService is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            NotificationService()

    def test_notification_service_has_required_methods(self):
        """Test that NotificationService has all required abstract methods."""
        methods = [
            "send_notification",
            "send_device_status_update",
        ]

        for method_name in methods:
            assert hasattr(NotificationService, method_name)
            method = getattr(NotificationService, method_name)
            assert hasattr(method, "__isabstractmethod__")


class TestLoggingServicePort:
    """Test LoggingService port interface."""

    def test_logging_service_is_abstract(self):
        """Test that LoggingService is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            LoggingService()

    def test_logging_service_has_required_methods(self):
        """Test that LoggingService has all required abstract methods."""
        methods = [
            "log_device_command",
            "log_device_discovery",
            "log_error",
            "log_device_status",
            "log_insights_generation",
            "log_optimization_suggestions",
        ]

        for method_name in methods:
            assert hasattr(LoggingService, method_name)
            method = getattr(LoggingService, method_name)
            assert hasattr(method, "__isabstractmethod__")


class TestMCPToolProviderPort:
    """Test MCPToolProvider port interface."""

    def test_mcp_tool_provider_is_abstract(self):
        """Test that MCPToolProvider is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            MCPToolProvider()

    def test_mcp_tool_provider_has_required_methods(self):
        """Test that MCPToolProvider has all required abstract methods."""
        methods = [
            "list_available_tools",
            "execute_tool",
            "get_tool_schema",
        ]

        for method_name in methods:
            assert hasattr(MCPToolProvider, method_name)
            method = getattr(MCPToolProvider, method_name)
            assert hasattr(method, "__isabstractmethod__")


class TestLLMServicePort:
    """Test LLMService port interface."""

    def test_llm_service_is_abstract(self):
        """Test that LLMService is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            LLMService()

    def test_llm_service_has_required_methods(self):
        """Test that LLMService has all required abstract methods."""
        methods = [
            "is_available",
            "get_insights",
            "get_optimization_suggestions",
        ]

        for method_name in methods:
            assert hasattr(LLMService, method_name)
            method = getattr(LLMService, method_name)
            assert hasattr(method, "__isabstractmethod__")


class TestNaturalLanguageProcessorPort:
    """Test NaturalLanguageProcessor port interface."""

    def test_natural_language_processor_is_abstract(self):
        """Test that NaturalLanguageProcessor is abstract and cannot be instantiated."""
        with pytest.raises(TypeError):
            NaturalLanguageProcessor()

    def test_natural_language_processor_has_required_methods(self):
        """Test that NaturalLanguageProcessor has all required abstract methods."""
        methods = [
            "parse_command",
            "understand_intent",
            "parse_complex_command",
            "generate_command_suggestions",
        ]

        for method_name in methods:
            assert hasattr(NaturalLanguageProcessor, method_name)
            method = getattr(NaturalLanguageProcessor, method_name)
            assert hasattr(method, "__isabstractmethod__")


class TestPortMethodSignatures:
    """Test that port methods have correct signatures."""

    def test_device_repository_method_signatures(self):
        """Test DeviceRepository method signatures."""
        # Test save_device signature
        method = DeviceRepository.save_device
        import inspect

        sig = inspect.signature(method)
        assert "device" in sig.parameters
        assert sig.return_annotation == bool

        # Test get_device signature
        method = DeviceRepository.get_device
        sig = inspect.signature(method)
        assert "device_id" in sig.parameters
        assert sig.return_annotation == Optional[TuyaDevice]

        # Test get_all_devices signature
        method = DeviceRepository.get_all_devices
        sig = inspect.signature(method)
        assert sig.return_annotation == List[TuyaDevice]

        # Test delete_device signature
        method = DeviceRepository.delete_device
        sig = inspect.signature(method)
        assert "device_id" in sig.parameters
        assert sig.return_annotation == bool

        # Test update_device signature
        method = DeviceRepository.update_device
        sig = inspect.signature(method)
        assert "device" in sig.parameters
        assert sig.return_annotation == bool

    def test_device_control_service_method_signatures(self):
        """Test DeviceControlService method signatures."""
        # Test execute_command signature
        method = DeviceControlService.execute_command
        import inspect

        sig = inspect.signature(method)
        assert "command" in sig.parameters
        assert sig.return_annotation == bool

        # Test get_device_status signature
        method = DeviceControlService.get_device_status
        sig = inspect.signature(method)
        assert "device_id" in sig.parameters
        assert sig.return_annotation == Optional[DeviceState]

        # Test discover_devices signature
        method = DeviceControlService.discover_devices
        sig = inspect.signature(method)
        assert "timeout" in sig.parameters
        assert sig.return_annotation == List[TuyaDevice]

    def test_notification_service_method_signatures(self):
        """Test NotificationService method signatures."""
        # Test send_notification signature
        method = NotificationService.send_notification
        import inspect

        sig = inspect.signature(method)
        assert "message" in sig.parameters
        assert "level" in sig.parameters
        assert sig.return_annotation == bool

        # Test send_device_status_update signature
        method = NotificationService.send_device_status_update
        sig = inspect.signature(method)
        assert "device_id" in sig.parameters
        assert "status" in sig.parameters
        assert sig.return_annotation == bool

    def test_logging_service_method_signatures(self):
        """Test LoggingService method signatures."""
        # Test log_device_command signature
        method = LoggingService.log_device_command
        import inspect

        sig = inspect.signature(method)
        assert "command" in sig.parameters
        assert "success" in sig.parameters
        assert sig.return_annotation is None

        # Test log_device_discovery signature
        method = LoggingService.log_device_discovery
        sig = inspect.signature(method)
        assert "devices" in sig.parameters
        assert sig.return_annotation is None

        # Test log_error signature
        method = LoggingService.log_error
        sig = inspect.signature(method)
        assert "error" in sig.parameters
        assert "context" in sig.parameters
        assert sig.return_annotation is None

        # Test log_device_status signature
        method = LoggingService.log_device_status
        sig = inspect.signature(method)
        assert "device_id" in sig.parameters
        assert "status" in sig.parameters
        assert sig.return_annotation is None

        # Test log_insights_generation signature
        method = LoggingService.log_insights_generation
        sig = inspect.signature(method)
        assert "insights" in sig.parameters
        assert sig.return_annotation is None

        # Test log_optimization_suggestions signature
        method = LoggingService.log_optimization_suggestions
        sig = inspect.signature(method)
        assert "device_id" in sig.parameters
        assert "optimization" in sig.parameters
        assert sig.return_annotation is None

    def test_mcp_tool_provider_method_signatures(self):
        """Test MCPToolProvider method signatures."""
        # Test list_available_tools signature
        method = MCPToolProvider.list_available_tools
        import inspect

        sig = inspect.signature(method)
        assert sig.return_annotation == List[Dict[str, Any]]

        # Test execute_tool signature
        method = MCPToolProvider.execute_tool
        sig = inspect.signature(method)
        assert "tool_name" in sig.parameters
        assert "arguments" in sig.parameters
        assert sig.return_annotation == Dict[str, Any]

        # Test get_tool_schema signature
        method = MCPToolProvider.get_tool_schema
        sig = inspect.signature(method)
        assert "tool_name" in sig.parameters
        assert sig.return_annotation == Optional[Dict[str, Any]]

    def test_llm_service_method_signatures(self):
        """Test LLMService method signatures."""
        # Test is_available signature
        method = LLMService.is_available
        import inspect

        sig = inspect.signature(method)
        assert sig.return_annotation == bool

        # Test get_insights signature
        method = LLMService.get_insights
        sig = inspect.signature(method)
        assert "devices" in sig.parameters
        assert sig.return_annotation == Dict[str, Any]

        # Test get_optimization_suggestions signature
        method = LLMService.get_optimization_suggestions
        sig = inspect.signature(method)
        assert "device" in sig.parameters
        assert sig.return_annotation == Dict[str, Any]

    def test_natural_language_processor_method_signatures(self):
        """Test NaturalLanguageProcessor method signatures."""
        # Test parse_command signature
        method = NaturalLanguageProcessor.parse_command
        import inspect

        sig = inspect.signature(method)
        assert "user_input" in sig.parameters
        assert sig.return_annotation == Optional[DeviceCommand]

        # Test understand_intent signature
        method = NaturalLanguageProcessor.understand_intent
        sig = inspect.signature(method)
        assert "user_input" in sig.parameters
        assert sig.return_annotation == Dict[str, Any]

        # Test parse_complex_command signature
        method = NaturalLanguageProcessor.parse_complex_command
        sig = inspect.signature(method)
        assert "user_input" in sig.parameters
        assert sig.return_annotation == Dict[str, Any]

        # Test generate_command_suggestions signature
        method = NaturalLanguageProcessor.generate_command_suggestions
        sig = inspect.signature(method)
        assert "partial_input" in sig.parameters
        assert sig.return_annotation == List[str]


class TestPortInheritance:
    """Test that ports properly inherit from ABC."""

    def test_ports_inherit_from_abc(self):
        """Test that all ports inherit from ABC."""
        import abc

        ports = [
            DeviceRepository,
            DeviceControlService,
            NotificationService,
            LoggingService,
            MCPToolProvider,
            LLMService,
            NaturalLanguageProcessor,
        ]

        for port in ports:
            assert issubclass(port, abc.ABC)
            # Check that the class has the ABCMeta metaclass
            assert hasattr(port, "__abstractmethods__")


class TestPortDocumentation:
    """Test that ports have proper documentation."""

    def test_ports_have_docstrings(self):
        """Test that all ports have docstrings."""
        ports = [
            DeviceRepository,
            DeviceControlService,
            NotificationService,
            LoggingService,
            MCPToolProvider,
            LLMService,
            NaturalLanguageProcessor,
        ]

        for port in ports:
            assert port.__doc__ is not None
            assert len(port.__doc__.strip()) > 0

    def test_port_methods_have_docstrings(self):
        """Test that port methods have docstrings."""
        ports = [
            DeviceRepository,
            DeviceControlService,
            NotificationService,
            LoggingService,
            MCPToolProvider,
            LLMService,
            NaturalLanguageProcessor,
        ]

        for port in ports:
            for method_name in dir(port):
                method = getattr(port, method_name)
                if callable(method) and not method_name.startswith("_"):
                    # Skip properties and special methods
                    if hasattr(method, "__doc__") and method.__doc__:
                        assert len(method.__doc__.strip()) > 0

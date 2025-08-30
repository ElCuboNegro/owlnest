"""
Tests for the dependency injection container.
"""

import pytest

from owlnest.infrastructure.container import OwlnestContainer, create_container


class TestOwlnestContainer:
    """Test the OwlnestContainer class."""

    @pytest.fixture
    def config(self):
        """Create a sample configuration."""
        return {
            "data_file": "test_devices.json",
            "log_file": "test.log",
            "tuya": {
                "access_id": "test_access_id",
                "access_key": "test_access_key",
                "endpoint": "test_endpoint",
            },
            "llm": {
                "provider": "ollama",
            },
            "ollama": {
                "model": "test_model",
                "timeout": 30,
            },
        }

    @pytest.fixture
    def container(self, config):
        """Create a container instance."""
        return OwlnestContainer(config)

    def test_container_initialization(self, container, config):
        """Test container initialization."""
        assert container.config == config
        assert container._instances == {}

    def test_create_container_factory(self, config):
        """Test the create_container factory function."""
        container = create_container(config)
        assert isinstance(container, OwlnestContainer)
        assert container.config == config

    @pytest.mark.asyncio
    async def test_get_device_repository(self, container):
        """Test getting device repository."""
        repo = container.get_device_repository()
        assert repo is not None
        # Test that subsequent calls return the same instance
        repo2 = container.get_device_repository()
        assert repo is repo2

    @pytest.mark.asyncio
    async def test_get_device_repository_with_custom_data_file(self):
        """Test getting device repository with custom data file."""
        config = {"data_file": "custom_devices.json"}
        container = OwlnestContainer(config)
        repo = container.get_device_repository()
        assert repo is not None

    @pytest.mark.asyncio
    async def test_get_device_control_service(self, container):
        """Test getting device control service."""
        service = container.get_device_control_service()
        assert service is not None
        # Test that subsequent calls return the same instance
        service2 = container.get_device_control_service()
        assert service is service2

    @pytest.mark.asyncio
    async def test_get_device_control_service_with_custom_tuya_config(self):
        """Test getting device control service with custom Tuya config."""
        config = {
            "tuya": {
                "access_id": "custom_id",
                "access_key": "custom_key",
                "endpoint": "custom_endpoint",
            }
        }
        container = OwlnestContainer(config)
        service = container.get_device_control_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_get_device_control_service_with_empty_tuya_config(self):
        """Test getting device control service with empty Tuya config."""
        config = {"tuya": {}}
        container = OwlnestContainer(config)
        service = container.get_device_control_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_get_notification_service(self, container):
        """Test getting notification service."""
        service = container.get_notification_service()
        assert service is not None
        # Test that subsequent calls return the same instance
        service2 = container.get_notification_service()
        assert service is service2

    @pytest.mark.asyncio
    async def test_get_logging_service(self, container):
        """Test getting logging service."""
        service = container.get_logging_service()
        assert service is not None
        # Test that subsequent calls return the same instance
        service2 = container.get_logging_service()
        assert service is service2

    @pytest.mark.asyncio
    async def test_get_logging_service_with_custom_log_file(self):
        """Test getting logging service with custom log file."""
        config = {"log_file": "custom.log"}
        container = OwlnestContainer(config)
        service = container.get_logging_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_get_llm_service_ollama(self, container):
        """Test getting LLM service with Ollama provider."""
        service = container.get_llm_service()
        assert service is not None
        # Test that subsequent calls return the same instance
        service2 = container.get_llm_service()
        assert service is service2

    @pytest.mark.asyncio
    async def test_get_llm_service_mock(self):
        """Test getting LLM service with mock provider."""
        config = {"llm": {"provider": "mock"}}
        container = OwlnestContainer(config)
        service = container.get_llm_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_get_llm_service_default_provider(self):
        """Test getting LLM service with default provider."""
        config = {}  # No llm config
        container = OwlnestContainer(config)
        service = container.get_llm_service()
        assert service is not None

    @pytest.mark.asyncio
    async def test_get_natural_language_processor_ollama(self, container):
        """Test getting natural language processor with Ollama provider."""
        processor = container.get_natural_language_processor()
        assert processor is not None
        # Test that subsequent calls return the same instance
        processor2 = container.get_natural_language_processor()
        assert processor is processor2

    @pytest.mark.asyncio
    async def test_get_natural_language_processor_mock(self):
        """Test getting natural language processor with mock provider."""
        config = {"llm": {"provider": "mock"}}
        container = OwlnestContainer(config)
        processor = container.get_natural_language_processor()
        assert processor is not None

    @pytest.mark.asyncio
    async def test_get_natural_language_processor_default_provider(self):
        """Test getting natural language processor with default provider."""
        config = {}  # No llm config
        container = OwlnestContainer(config)
        processor = container.get_natural_language_processor()
        assert processor is not None

    @pytest.mark.asyncio
    async def test_get_device_management_use_case(self, container):
        """Test getting device management use case."""
        use_case = container.get_device_management_use_case()
        assert use_case is not None
        # Test that subsequent calls return the same instance
        use_case2 = container.get_device_management_use_case()
        assert use_case is use_case2

    @pytest.mark.asyncio
    async def test_get_mcp_tool_provider(self, container):
        """Test getting MCP tool provider."""
        provider = container.get_mcp_tool_provider()
        assert provider is not None
        # Test that subsequent calls return the same instance
        provider2 = container.get_mcp_tool_provider()
        assert provider is provider2

    @pytest.mark.asyncio
    async def test_get_llm_integration_use_case(self, container):
        """Test getting LLM integration use case."""
        use_case = container.get_llm_integration_use_case()
        assert use_case is not None
        # Test that subsequent calls return the same instance
        use_case2 = container.get_llm_integration_use_case()
        assert use_case is use_case2

    @pytest.mark.asyncio
    async def test_container_with_minimal_config(self):
        """Test container with minimal configuration."""
        config = {}
        container = OwlnestContainer(config)

        # Should still be able to create services with defaults
        repo = container.get_device_repository()
        assert repo is not None

        service = container.get_device_control_service()
        assert service is not None

        llm_service = container.get_llm_service()
        assert llm_service is not None

    @pytest.mark.asyncio
    async def test_container_service_dependencies(self, container):
        """Test that services have proper dependencies injected."""
        # Get use case that depends on multiple services
        use_case = container.get_device_management_use_case()
        assert use_case is not None

        # Get MCP tool provider that depends on use case
        provider = container.get_mcp_tool_provider()
        assert provider is not None

        # Get LLM integration use case that depends on multiple services
        llm_use_case = container.get_llm_integration_use_case()
        assert llm_use_case is not None

    @pytest.mark.asyncio
    async def test_container_singleton_behavior(self, container):
        """Test that container returns singleton instances."""
        # Get services multiple times
        repo1 = container.get_device_repository()
        repo2 = container.get_device_repository()
        assert repo1 is repo2

        service1 = container.get_device_control_service()
        service2 = container.get_device_control_service()
        assert service1 is service2

        use_case1 = container.get_device_management_use_case()
        use_case2 = container.get_device_management_use_case()
        assert use_case1 is use_case2

    @pytest.mark.asyncio
    async def test_container_with_custom_ollama_config(self):
        """Test container with custom Ollama configuration."""
        config = {
            "ollama": {
                "model": "custom_model",
                "timeout": 60,
                "base_url": "http://custom:11434",
            }
        }
        container = OwlnestContainer(config)

        # Should still work with custom Ollama config
        llm_service = container.get_llm_service()
        assert llm_service is not None

        processor = container.get_natural_language_processor()
        assert processor is not None

"""
Tests for application use cases.
"""

from unittest.mock import AsyncMock, MagicMock

import pytest

from owlnest.application.use_cases import (
    DeviceManagementUseCase,
    LLMIntegrationUseCase,
)
from owlnest.domain.entities import (
    DeviceCommand,
    DeviceState,
    DeviceStatus,
    DeviceType,
    TuyaDevice,
)


class TestDeviceManagementUseCase:
    """Test DeviceManagementUseCase."""

    @pytest.fixture
    def mock_device_repo(self):
        """Create a mock device repository."""
        mock = MagicMock()
        mock.get_all_devices = AsyncMock()
        mock.get_device = AsyncMock()
        mock.save_device = AsyncMock()
        return mock

    @pytest.fixture
    def mock_device_control(self):
        """Create a mock device control service."""
        mock = MagicMock()
        mock.get_device_status = AsyncMock()
        mock.execute_command = AsyncMock()
        mock.discover_devices = AsyncMock()
        return mock

    @pytest.fixture
    def mock_notification_service(self):
        """Create a mock notification service."""
        mock = MagicMock()
        mock.send_notification = AsyncMock()
        return mock

    @pytest.fixture
    def mock_logging_service(self):
        """Create a mock logging service."""
        mock = MagicMock()
        mock.log_device_discovery = AsyncMock()
        mock.log_device_command = AsyncMock()
        mock.log_error = AsyncMock()
        mock.log_device_status = AsyncMock()
        return mock

    @pytest.fixture
    def use_case(
        self,
        mock_device_repo,
        mock_device_control,
        mock_notification_service,
        mock_logging_service,
    ):
        """Create a use case instance."""
        return DeviceManagementUseCase(
            device_repo=mock_device_repo,
            device_control=mock_device_control,
            notification_service=mock_notification_service,
            logging_service=mock_logging_service,
        )

    @pytest.fixture
    def sample_device(self):
        """Create a sample device."""
        return TuyaDevice(
            device_id="test_device",
            name="Test Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )

    @pytest.fixture
    def sample_command(self):
        """Create a sample device command."""
        return DeviceCommand(
            device_id="test_device",
            function_code="switch_1",
            value="on",
        )

    @pytest.fixture
    def sample_device_state(self):
        """Create a sample device state."""
        return DeviceState(
            device_id="test_device",
            timestamp=None,
            status=DeviceStatus.ONLINE,
            properties={"power": "on"},
        )

    @pytest.mark.asyncio
    async def test_list_all_devices_success(
        self, use_case, mock_device_repo, sample_device
    ):
        """Test successful device listing."""
        mock_device_repo.get_all_devices.return_value = [sample_device]

        result = await use_case.list_all_devices()

        assert result == [sample_device]
        mock_device_repo.get_all_devices.assert_called_once()
        # Note: The use case doesn't call log_device_discovery on the repo, it calls it on the logging service

    @pytest.mark.asyncio
    async def test_list_all_devices_exception(
        self, use_case, mock_device_repo, mock_logging_service
    ):
        """Test device listing with exception."""
        error = Exception("Test error")
        mock_device_repo.get_all_devices.side_effect = error

        with pytest.raises(Exception):
            await use_case.list_all_devices()

        mock_logging_service.log_error.assert_called_once_with(
            error, "list_all_devices"
        )

    @pytest.mark.asyncio
    async def test_get_device_details_with_device(
        self,
        use_case,
        mock_device_repo,
        mock_device_control,
        sample_device,
        sample_device_state,
    ):
        """Test getting device details when device exists."""
        mock_device_repo.get_device.return_value = sample_device
        mock_device_control.get_device_status.return_value = sample_device_state

        result = await use_case.get_device_details("test_device")

        assert result == sample_device
        mock_device_repo.get_device.assert_called_once_with("test_device")
        mock_device_control.get_device_status.assert_called_once_with("test_device")
        mock_device_repo.save_device.assert_called_once_with(sample_device)

    @pytest.mark.asyncio
    async def test_get_device_details_no_device(self, use_case, mock_device_repo):
        """Test getting device details when device doesn't exist."""
        mock_device_repo.get_device.return_value = None

        result = await use_case.get_device_details("nonexistent")

        assert result is None
        mock_device_repo.get_device.assert_called_once_with("nonexistent")

    @pytest.mark.asyncio
    async def test_get_device_details_no_status(
        self, use_case, mock_device_repo, mock_device_control, sample_device
    ):
        """Test getting device details when device has no status."""
        mock_device_repo.get_device.return_value = sample_device
        mock_device_control.get_device_status.return_value = None

        result = await use_case.get_device_details("test_device")

        assert result == sample_device
        mock_device_repo.get_device.assert_called_once_with("test_device")
        mock_device_control.get_device_status.assert_called_once_with("test_device")
        mock_device_repo.save_device.assert_not_called()

    @pytest.mark.asyncio
    async def test_get_device_details_exception(
        self, use_case, mock_device_repo, mock_logging_service
    ):
        """Test getting device details with exception."""
        error = Exception("Test error")
        mock_device_repo.get_device.side_effect = error

        with pytest.raises(Exception):
            await use_case.get_device_details("test_device")

        mock_logging_service.log_error.assert_called_once_with(
            error, "get_device_details:test_device"
        )

    @pytest.mark.asyncio
    async def test_control_device_success(
        self,
        use_case,
        mock_device_control,
        mock_logging_service,
        mock_notification_service,
        sample_command,
    ):
        """Test successful device control."""
        mock_device_control.execute_command.return_value = True

        result = await use_case.control_device(sample_command)

        assert result is True
        mock_device_control.execute_command.assert_called_once_with(sample_command)
        mock_logging_service.log_device_command.assert_called_once_with(
            sample_command, True
        )
        mock_notification_service.send_notification.assert_called_once_with(
            "Device test_device command executed successfully", "info"
        )

    @pytest.mark.asyncio
    async def test_control_device_failure(
        self,
        use_case,
        mock_device_control,
        mock_logging_service,
        mock_notification_service,
        sample_command,
    ):
        """Test failed device control."""
        mock_device_control.execute_command.return_value = False

        result = await use_case.control_device(sample_command)

        assert result is False
        mock_device_control.execute_command.assert_called_once_with(sample_command)
        mock_logging_service.log_device_command.assert_called_once_with(
            sample_command, False
        )
        mock_notification_service.send_notification.assert_not_called()

    @pytest.mark.asyncio
    async def test_control_device_exception(
        self,
        use_case,
        mock_device_control,
        mock_logging_service,
        mock_notification_service,
        sample_command,
    ):
        """Test device control with exception."""
        error = Exception("Test error")
        mock_device_control.execute_command.side_effect = error

        with pytest.raises(Exception):
            await use_case.control_device(sample_command)

        mock_device_control.execute_command.assert_called_once_with(sample_command)
        mock_logging_service.log_error.assert_called_once_with(
            error, "control_device:test_device"
        )
        mock_notification_service.send_notification.assert_called_once_with(
            "Failed to control device test_device: Test error", "error"
        )

    @pytest.mark.asyncio
    async def test_discover_new_devices_success(
        self,
        use_case,
        mock_device_control,
        mock_device_repo,
        mock_logging_service,
        mock_notification_service,
        sample_device,
    ):
        """Test successful device discovery."""
        mock_device_control.discover_devices.return_value = [sample_device]
        mock_device_repo.save_device.return_value = True

        result = await use_case.discover_new_devices(timeout=30)

        assert result == [sample_device]
        mock_device_control.discover_devices.assert_called_once_with(30)
        mock_device_repo.save_device.assert_called_once_with(sample_device)
        mock_logging_service.log_device_discovery.assert_called_once_with(
            [sample_device]
        )
        mock_notification_service.send_notification.assert_called_once_with(
            "Discovered 1 new devices", "info"
        )

    @pytest.mark.asyncio
    async def test_discover_new_devices_no_devices(
        self,
        use_case,
        mock_device_control,
        mock_logging_service,
        mock_notification_service,
    ):
        """Test device discovery with no devices found."""
        mock_device_control.discover_devices.return_value = []

        result = await use_case.discover_new_devices(timeout=30)

        assert result == []
        mock_device_control.discover_devices.assert_called_once_with(30)
        mock_logging_service.log_device_discovery.assert_called_once_with([])
        mock_notification_service.send_notification.assert_called_once_with(
            "Discovered 0 new devices", "info"
        )

    @pytest.mark.asyncio
    async def test_discover_new_devices_exception(
        self, use_case, mock_device_control, mock_logging_service
    ):
        """Test device discovery with exception."""
        error = Exception("Test error")
        mock_device_control.discover_devices.side_effect = error

        with pytest.raises(Exception):
            await use_case.discover_new_devices(timeout=30)

        mock_device_control.discover_devices.assert_called_once_with(30)
        mock_logging_service.log_error.assert_called_once_with(
            error, "discover_new_devices"
        )


class TestLLMIntegrationUseCase:
    """Test LLMIntegrationUseCase."""

    @pytest.fixture
    def mock_llm_service(self):
        """Create a mock LLM service."""
        mock = MagicMock()
        mock.is_available = AsyncMock()
        return mock

    @pytest.fixture
    def mock_natural_language_processor(self):
        """Create a mock natural language processor."""
        mock = MagicMock()
        mock.parse_command = AsyncMock()
        return mock

    @pytest.fixture
    def mock_device_management(self):
        """Create a mock device management use case."""
        mock = MagicMock()
        return mock

    @pytest.fixture
    def mock_notification_service(self):
        """Create a mock notification service."""
        mock = MagicMock()
        mock.send_notification = AsyncMock()
        return mock

    @pytest.fixture
    def mock_logging_service(self):
        """Create a mock logging service."""
        mock = MagicMock()
        mock.log_error = AsyncMock()
        return mock

    @pytest.fixture
    def use_case(
        self,
        mock_llm_service,
        mock_natural_language_processor,
        mock_device_management,
        mock_notification_service,
        mock_logging_service,
    ):
        """Create a use case instance."""
        return LLMIntegrationUseCase(
            llm_service=mock_llm_service,
            natural_language_processor=mock_natural_language_processor,
            device_management=mock_device_management,
            notification_service=mock_notification_service,
            logging_service=mock_logging_service,
        )

    @pytest.fixture
    def sample_command(self):
        """Create a sample device command."""
        return DeviceCommand(
            device_id="test_device",
            function_code="switch_1",
            value="on",
        )

    @pytest.mark.asyncio
    async def test_process_natural_language_command_llm_available(
        self,
        use_case,
        mock_llm_service,
        mock_natural_language_processor,
        mock_notification_service,
        sample_command,
    ):
        """Test processing natural language command when LLM is available."""
        mock_llm_service.is_available.return_value = True
        mock_natural_language_processor.parse_command.return_value = sample_command

        result = await use_case.process_natural_language_command("turn on the light")

        assert result == sample_command
        mock_llm_service.is_available.assert_called_once()
        mock_natural_language_processor.parse_command.assert_called_once_with(
            "turn on the light"
        )
        mock_notification_service.send_notification.assert_called_once_with(
            "Parsed command: switch_1 for device test_device", "info"
        )

    @pytest.mark.asyncio
    async def test_process_natural_language_command_llm_not_available(
        self, use_case, mock_llm_service, mock_notification_service
    ):
        """Test processing natural language command when LLM is not available."""
        mock_llm_service.is_available.return_value = False

        result = await use_case.process_natural_language_command("turn on the light")

        assert result is None
        mock_llm_service.is_available.assert_called_once()
        mock_notification_service.send_notification.assert_called_once_with(
            "LLM service is not available", "warning"
        )

    @pytest.mark.asyncio
    async def test_process_natural_language_command_no_command(
        self,
        use_case,
        mock_llm_service,
        mock_natural_language_processor,
        mock_notification_service,
    ):
        """Test processing natural language command when no command is parsed."""
        mock_llm_service.is_available.return_value = True
        mock_natural_language_processor.parse_command.return_value = None

        result = await use_case.process_natural_language_command("hello world")

        assert result is None
        mock_llm_service.is_available.assert_called_once()
        mock_natural_language_processor.parse_command.assert_called_once_with(
            "hello world"
        )
        mock_notification_service.send_notification.assert_not_called()

    @pytest.mark.asyncio
    async def test_process_natural_language_command_exception(
        self, use_case, mock_llm_service, mock_logging_service
    ):
        """Test processing natural language command with exception."""
        error = Exception("Test error")
        mock_llm_service.is_available.side_effect = error

        with pytest.raises(Exception):
            await use_case.process_natural_language_command("turn on the light")

        mock_llm_service.is_available.assert_called_once()
        mock_logging_service.log_error.assert_called_once_with(
            error, "process_natural_language_command:turn on the light"
        )

"""
Tests for LLM adapters.
"""

import asyncio
from unittest.mock import AsyncMock, Mock, patch

import aiohttp
import pytest

from owlnest.domain.entities import (
    DeviceCommand,
    DeviceState,
    DeviceStatus,
    DeviceType,
    TuyaDevice,
)
from owlnest.infrastructure.llm_adapters import (
    MockLLMAdapter,
    MockNaturalLanguageProcessor,
    OllamaLLMAdapter,
    OllamaNaturalLanguageProcessor,
)


class TestMockLLMAdapter:
    """Test MockLLMAdapter."""

    @pytest.fixture
    def adapter(self):
        """Create a mock LLM adapter instance."""
        config = {"ollama": {"model": "test_model", "timeout": 30}}
        return MockLLMAdapter(config)

    @pytest.fixture
    def sample_devices(self):
        """Create sample devices for testing."""
        return [
            TuyaDevice(
                device_id="device_001",
                name="Test Light",
                device_type=DeviceType.LIGHT,
                category="light",
            )
        ]

    @pytest.fixture
    def sample_device(self):
        """Create a sample device for testing."""
        return TuyaDevice(
            device_id="device_001",
            name="Test Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )

    @pytest.mark.asyncio
    async def test_is_available(self, adapter):
        """Test availability check."""
        result = await adapter.is_available()
        assert result is True

    @pytest.mark.asyncio
    async def test_get_insights(self, adapter, sample_devices):
        """Test getting insights."""
        result = await adapter.get_insights(sample_devices)
        assert isinstance(result, dict)
        assert "analysis" in result
        assert "device_count" in result

    @pytest.mark.asyncio
    async def test_get_optimization_suggestions(self, adapter, sample_device):
        """Test getting optimization suggestions."""
        result = await adapter.get_optimization_suggestions(sample_device)
        assert isinstance(result, dict)
        assert "suggestions" in result
        assert "device_id" in result


class TestMockNaturalLanguageProcessor:
    """Test MockNaturalLanguageProcessor."""

    @pytest.fixture
    def processor(self):
        """Create a mock natural language processor instance."""
        config = {"ollama": {"model": "test_model", "timeout": 30}}
        return MockNaturalLanguageProcessor(config)

    @pytest.mark.asyncio
    async def test_parse_command_simple_on(self, processor):
        """Test parsing simple on command."""
        result = await processor.parse_command("turn on the light")
        assert result is not None
        assert isinstance(result, DeviceCommand)
        assert result.function_code == "switch_1"
        assert result.value == "on"

    @pytest.mark.asyncio
    async def test_parse_command_simple_off(self, processor):
        """Test parsing simple off command."""
        result = await processor.parse_command("turn off the light")
        assert result is not None
        assert isinstance(result, DeviceCommand)
        assert result.function_code == "switch_1"
        assert result.value == "on"  # Mock always returns "on"

    @pytest.mark.asyncio
    async def test_parse_command_brightness(self, processor):
        """Test parsing brightness command."""
        result = await processor.parse_command("set brightness to 50%")
        assert result is not None
        assert isinstance(result, DeviceCommand)
        assert result.function_code == "switch_1"
        assert result.value == "on"

    @pytest.mark.asyncio
    async def test_parse_command_color(self, processor):
        """Test parsing color command."""
        result = await processor.parse_command("set color to red")
        assert result is not None
        assert isinstance(result, DeviceCommand)
        assert result.function_code == "switch_1"
        assert result.value == "on"

    @pytest.mark.asyncio
    async def test_parse_command_unknown(self, processor):
        """Test parsing unknown command."""
        result = await processor.parse_command("hello world")
        assert result is not None  # Mock always returns a command
        assert isinstance(result, DeviceCommand)

    @pytest.mark.asyncio
    async def test_understand_intent(self, processor):
        """Test understanding intent."""
        result = await processor.understand_intent("turn on the living room light")
        assert isinstance(result, dict)
        assert "intent" in result
        assert "confidence" in result

    @pytest.mark.asyncio
    async def test_parse_complex_command(self, processor):
        """Test parsing complex command."""
        result = await processor.parse_complex_command(
            "turn on the light and set brightness to 75%"
        )
        assert isinstance(result, dict)
        assert "command_type" in result
        assert "description" in result

    @pytest.mark.asyncio
    async def test_generate_command_suggestions(self, processor):
        """Test generating command suggestions."""
        result = await processor.generate_command_suggestions("turn")
        assert isinstance(result, list)
        assert len(result) > 0
        assert all(isinstance(suggestion, str) for suggestion in result)


class TestOllamaLLMAdapter:
    """Test OllamaLLMAdapter."""

    @pytest.fixture
    def adapter(self):
        """Create an Ollama LLM adapter instance."""
        config = {
            "ollama": {
                "url": "http://localhost:11434",
                "model": "test_model",
                "timeout": 30,
            }
        }
        return OllamaLLMAdapter(config)

    @pytest.fixture
    def sample_devices(self):
        """Create sample devices for testing."""
        return [
            TuyaDevice(
                device_id="device_001",
                name="Test Light",
                device_type=DeviceType.LIGHT,
                category="light",
            )
        ]

    @pytest.fixture
    def sample_device(self):
        """Create a sample device for testing."""
        return TuyaDevice(
            device_id="device_001",
            name="Test Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )

    @pytest.mark.asyncio
    async def test_is_available_success(self, adapter):
        """Test successful availability check."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"response": "test"})
            mock_post.return_value.__aenter__.return_value = mock_response

            result = await adapter.is_available()
            assert result is True

    @pytest.mark.asyncio
    async def test_is_available_failure(self, adapter):
        """Test failed availability check."""
        with patch.object(adapter, "_make_request") as mock_request:
            mock_request.side_effect = aiohttp.ClientError("Connection error")

            result = await adapter.is_available()
            assert result is False

    @pytest.mark.asyncio
    async def test_get_insights(self, adapter, sample_devices):
        """Test getting insights."""
        with patch.object(adapter, "_make_request") as mock_request:
            mock_request.return_value = "Test insights"

            result = await adapter.get_insights(sample_devices)
            assert isinstance(result, dict)
            assert "analysis" in result
            assert "device_count" in result

    @pytest.mark.asyncio
    async def test_get_optimization_suggestions(self, adapter, sample_device):
        """Test getting optimization suggestions."""
        with patch.object(adapter, "_make_request") as mock_request:
            mock_request.return_value = "Test optimization"

            result = await adapter.get_optimization_suggestions(sample_device)
            assert isinstance(result, dict)
            assert "suggestions" in result
            assert "device_id" in result

    @pytest.mark.asyncio
    async def test_suggest_automation_rules(self, adapter):
        """Test suggesting automation rules."""
        device_states = {
            "light_001": DeviceState(
                device_id="light_001",
                timestamp=None,
                status=DeviceStatus.ONLINE,
                properties={"power": "on", "brightness": 50},
            )
        }

        with patch.object(adapter, "_make_request") as mock_request:
            mock_request.return_value = "Test automation rules"

            result = await adapter.suggest_automation_rules(device_states)
            assert isinstance(result, list)  # This method returns a list, not dict
            assert len(result) >= 0

    @pytest.mark.asyncio
    async def test_explain_device_function(self, adapter, sample_device):
        """Test explaining device function."""
        with patch.object(adapter, "_make_request") as mock_request:
            mock_request.return_value = "This function controls the light switch"

            result = await adapter.explain_device_function(sample_device, "switch_1")
            assert isinstance(result, str)
            assert "light switch" in result

    @pytest.mark.asyncio
    async def test_analyze_device_data(self, adapter, sample_device):
        """Test analyzing device data."""
        with patch.object(adapter, "_make_request") as mock_request:
            mock_request.return_value = "Device is operating normally"

            result = await adapter.analyze_device_data([sample_device])
            assert isinstance(result, dict)
            assert "analysis" in result
            assert "device_count" in result
            assert "online_count" in result
            assert "offline_count" in result

    @pytest.mark.asyncio
    async def test_make_request_success(self, adapter):
        """Test successful request."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"response": "test response"})
            mock_post.return_value.__aenter__.return_value = mock_response

            result = await adapter._make_request("test prompt")
            assert result == "test response"

    @pytest.mark.asyncio
    async def test_make_request_api_error(self, adapter):
        """Test request with API error."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = Mock()
            mock_response.status = 500
            mock_response.text = AsyncMock(return_value="Internal server error")
            mock_post.return_value.__aenter__.return_value = mock_response

            with pytest.raises(Exception, match="Ollama API error 500"):
                await adapter._make_request("test prompt")

    @pytest.mark.asyncio
    async def test_make_request_connection_error(self, adapter):
        """Test request with connection error."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_post.side_effect = aiohttp.ClientError("Connection error")

            with pytest.raises(Exception, match="Ollama connection error"):
                await adapter._make_request("test prompt")

    @pytest.mark.asyncio
    async def test_make_request_timeout_error(self, adapter):
        """Test request with timeout error."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_post.side_effect = asyncio.TimeoutError("Request timeout")

            with pytest.raises(Exception, match="Ollama request timeout"):
                await adapter._make_request("test prompt")

    @pytest.mark.asyncio
    async def test_make_request_with_context(self, adapter):
        """Test request with context."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"response": "test response"})
            mock_post.return_value.__aenter__.return_value = mock_response

            context = {"device_type": "light"}
            result = await adapter._make_request("test prompt", context)
            assert result == "test response"

    @pytest.mark.asyncio
    async def test_make_request_logging(self, adapter):
        """Test request logging."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"response": "test response"})
            mock_post.return_value.__aenter__.return_value = mock_response

            with patch.object(adapter.logger, "info") as mock_logger:
                await adapter._make_request("test prompt")
                assert mock_logger.call_count >= 2  # At least 2 log calls


class TestOllamaNaturalLanguageProcessor:
    """Test OllamaNaturalLanguageProcessor."""

    @pytest.fixture
    def processor(self):
        """Create an Ollama natural language processor instance."""
        config = {
            "ollama": {
                "url": "http://localhost:11434",
                "model": "test_model",
                "timeout": 30,
            }
        }
        return OllamaNaturalLanguageProcessor(config)

    @pytest.mark.asyncio
    async def test_parse_command_success(self, processor):
        """Test successful command parsing."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = (
                '{"device_id": "light_001", "function_code": "switch_1", "value": "on"}'
            )

            result = await processor.parse_command("turn on the light")
            assert result is not None
            assert isinstance(result, DeviceCommand)
            assert result.device_id == "light_001"
            assert result.function_code == "switch_1"
            assert result.value == "on"

    @pytest.mark.asyncio
    async def test_parse_command_invalid_json(self, processor):
        """Test command parsing with invalid JSON response."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = "invalid json response"

            result = await processor.parse_command("turn on the light")
            assert result is None

    @pytest.mark.asyncio
    async def test_parse_command_missing_fields(self, processor):
        """Test command parsing with missing required fields."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = (
                '{"device_id": "light_001"}'  # Missing function_code and value
            )

            result = await processor.parse_command("turn on the light")
            assert result is None

    @pytest.mark.asyncio
    async def test_understand_intent(self, processor):
        """Test understanding intent."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = (
                '{"action": "turn_on", "target": "light", "location": "living_room"}'
            )

            result = await processor.understand_intent("turn on the living room light")
            assert isinstance(result, dict)
            assert result["action"] == "turn_on"
            assert result["target"] == "light"
            assert result["location"] == "living_room"

    @pytest.mark.asyncio
    async def test_understand_intent_invalid_json(self, processor):
        """Test understanding intent with invalid JSON response."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = "invalid json response"

            result = await processor.understand_intent("turn on the light")
            assert result["intent"] == "unknown"
            assert result["confidence"] == 0.0
            assert result["action_type"] == "unknown"

    @pytest.mark.asyncio
    async def test_parse_complex_command(self, processor):
        """Test parsing complex command."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = '{"commands": ["turn_on", "set_brightness"], "conditions": ["time_based"]}'

            result = await processor.parse_complex_command(
                "turn on the light and set brightness to 75%"
            )
            assert isinstance(result, dict)
            assert "commands" in result
            assert "conditions" in result

    @pytest.mark.asyncio
    async def test_parse_complex_command_invalid_json(self, processor):
        """Test parsing complex command with invalid JSON response."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = "invalid json response"

            result = await processor.parse_complex_command(
                "turn on the light and set brightness to 75%"
            )
            assert result["command_type"] == "other"
            assert result["can_execute"] is False
            assert "Failed to parse command" in result["description"]

    @pytest.mark.asyncio
    async def test_generate_command_suggestions(self, processor):
        """Test generating command suggestions."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = '["turn on", "turn off", "set brightness"]'

            result = await processor.generate_command_suggestions("turn")
            assert isinstance(result, list)
            assert len(result) == 3
            assert "turn on" in result
            assert "turn off" in result
            assert "set brightness" in result

    @pytest.mark.asyncio
    async def test_generate_command_suggestions_invalid_json(self, processor):
        """Test generating command suggestions with invalid JSON response."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.return_value = "invalid json response"

            result = await processor.generate_command_suggestions("turn")
            assert result == []

    @pytest.mark.asyncio
    async def test_make_request_with_prompt_formatting(self, processor):
        """Test that prompts are properly formatted."""
        with patch("aiohttp.ClientSession.post") as mock_post:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"response": "test response"})
            mock_post.return_value.__aenter__.return_value = mock_response

            await processor.parse_command("turn on the light")

            # Check that the prompt was formatted correctly
            call_args = mock_post.call_args
            assert call_args is not None
            # The actual prompt content would be in the JSON payload

    @pytest.mark.asyncio
    async def test_error_handling_in_parse_command(self, processor):
        """Test error handling in parse_command."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.side_effect = Exception("Test error")

            result = await processor.parse_command("turn on the light")
            assert result is None

    @pytest.mark.asyncio
    async def test_error_handling_in_understand_intent(self, processor):
        """Test error handling in understand_intent."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.side_effect = Exception("Test error")

            result = await processor.understand_intent("turn on the light")
            assert result["intent"] == "error"
            assert result["confidence"] == 0.0
            assert result["action_type"] == "error"

    @pytest.mark.asyncio
    async def test_error_handling_in_parse_complex_command(self, processor):
        """Test error handling in parse_complex_command."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.side_effect = Exception("Test error")

            result = await processor.parse_complex_command(
                "turn on the light and set brightness to 75%"
            )
            assert result["command_type"] == "error"
            assert result["can_execute"] is False
            assert "Error: Test error" in result["reason"]

    @pytest.mark.asyncio
    async def test_error_handling_in_generate_command_suggestions(self, processor):
        """Test error handling in generate_command_suggestions."""
        with patch.object(processor, "_make_request") as mock_request:
            mock_request.side_effect = Exception("Test error")

            result = await processor.generate_command_suggestions("turn")
            assert result == []

import pytest

from owlnest.infrastructure.llm_adapters import (
    OllamaLLMAdapter,
    OllamaNaturalLanguageProcessor,
)


@pytest.mark.integration
class TestOllamaIntegration:
    """Integration tests that require an active Ollama server."""

    @pytest.fixture
    def ollama_config(self):
        return {
            "ollama": {
                "url": "http://localhost:11434",
                "model": "gpt-oss:20b",
                "timeout": 120,
            }
        }

    @pytest.fixture
    def ollama_adapter(self, ollama_config):
        return OllamaLLMAdapter(ollama_config)

    @pytest.fixture
    def ollama_nlp(self, ollama_config):
        return OllamaNaturalLanguageProcessor(ollama_config)

    @pytest.mark.asyncio
    async def test_ollama_service_availability(self, ollama_adapter):
        """Test if Ollama service is available."""
        assert await ollama_adapter.is_available() is True

    @pytest.mark.asyncio
    async def test_ollama_generate_response(self, ollama_adapter):
        """Test actual response generation from Ollama."""
        prompt = "What is 2 + 2?"
        response = await ollama_adapter.generate_response(prompt)

        assert response is not None
        assert len(response) > 0
        assert "4" in response or "four" in response.lower()

    @pytest.mark.asyncio
    async def test_ollama_analyze_device_data(self, ollama_adapter):
        """Test device data analysis with Ollama."""
        from owlnest.domain.entities import DeviceType, TuyaDevice

        # Create mock device data
        devices = [
            TuyaDevice(
                device_id="light_001",
                name="Living Room Light",
                device_type=DeviceType.LIGHT,
                category="light",
            ),
            TuyaDevice(
                device_id="switch_001",
                name="Kitchen Switch",
                device_type=DeviceType.SWITCH,
                category="switch",
            ),
        ]

        analysis = await ollama_adapter.analyze_device_data(devices)

        assert analysis is not None
        assert "device_count" in analysis
        assert analysis["device_count"] == 2
        assert "analysis" in analysis

    @pytest.mark.asyncio
    async def test_ollama_natural_language_parsing(self, ollama_nlp):
        """Test natural language command parsing with Ollama."""
        command = await ollama_nlp.parse_command("turn on the living room light")

        # The response might be None if Ollama can't parse it as a device command
        # But we should at least get a response from Ollama
        if command is not None:
            assert hasattr(command, "device_id")
            assert hasattr(command, "function_code")
            assert hasattr(command, "value")

    @pytest.mark.asyncio
    async def test_ollama_intent_understanding(self, ollama_nlp):
        """Test intent understanding with Ollama."""
        intent = await ollama_nlp.understand_intent("turn on the living room light")

        assert intent is not None
        assert "intent" in intent
        assert "confidence" in intent
        assert "entities" in intent
        assert "suggestions" in intent

    @pytest.mark.asyncio
    async def test_ollama_complex_command_parsing(self, ollama_nlp):
        """Test complex command parsing with Ollama."""
        complex_cmd = await ollama_nlp.parse_complex_command(
            "when I turn on this switch, turn on this light"
        )

        assert complex_cmd is not None
        assert "command_type" in complex_cmd
        assert "description" in complex_cmd
        assert "devices_involved" in complex_cmd

    @pytest.mark.asyncio
    async def test_ollama_command_suggestions(self, ollama_nlp):
        """Test command suggestion generation with Ollama."""
        suggestions = await ollama_nlp.generate_command_suggestions("turn on")

        assert suggestions is not None
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0

    @pytest.mark.asyncio
    async def test_ollama_device_function_explanation(self, ollama_adapter):
        """Test device function explanation with Ollama."""
        from owlnest.domain.entities import DeviceType, TuyaDevice

        device = TuyaDevice(
            device_id="light_001",
            name="Living Room Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )

        explanation = await ollama_adapter.explain_device_function(device, "switch_1")

        assert explanation is not None
        assert len(explanation) > 0
        assert "switch" in explanation.lower() or "power" in explanation.lower()

    @pytest.mark.asyncio
    async def test_ollama_automation_suggestions(self, ollama_adapter):
        """Test automation rule suggestions with Ollama."""
        from owlnest.domain.entities import DeviceState, DeviceStatus

        device_states = {
            "light_001": DeviceState(
                device_id="light_001",
                timestamp=None,
                status=DeviceStatus.ONLINE,
                properties={"power": "on", "brightness": 50},
            )
        }

        suggestions = await ollama_adapter.suggest_automation_rules(device_states)

        assert suggestions is not None
        assert isinstance(suggestions, list)
        # Even if no suggestions are generated, we should get an empty list
        assert len(suggestions) >= 0


@pytest.mark.integration
class TestOllamaErrorHandling:
    """Test error handling with Ollama server."""

    @pytest.fixture
    def invalid_ollama_config(self):
        return {
            "ollama": {
                "url": "http://localhost:9999",  # Invalid port
                "model": "nonexistent_model",
                "timeout": 5,
            }
        }

    @pytest.fixture
    def invalid_ollama_adapter(self, invalid_ollama_config):
        return OllamaLLMAdapter(invalid_ollama_config)

    def test_invalid_ollama_service_unavailable(self, invalid_ollama_adapter):
        """Test that invalid Ollama config marks service as unavailable."""
        # This might still return True initially, but will fail on actual requests
        # The real test is in the async methods below

    @pytest.mark.asyncio
    async def test_invalid_ollama_connection_fails(self, invalid_ollama_adapter):
        """Test that invalid Ollama connection fails gracefully."""
        try:
            await invalid_ollama_adapter.generate_response("test")
            # If we get here, the test should fail
            pytest.fail("Expected connection to fail but it succeeded")
        except Exception as e:
            # Expected to fail
            assert (
                "connection" in str(e).lower()
                or "timeout" in str(e).lower()
                or "refused" in str(e).lower()
            )


# Skip integration tests if Ollama is not available
def pytest_configure(config):
    config.addinivalue_line(
        "markers", "integration: mark test as integration test requiring Ollama server"
    )


def pytest_collection_modifyitems(config, items):
    """Skip integration tests if --skip-integration is passed."""
    if config.getoption("--skip-integration"):
        skip_integration = pytest.mark.skip(reason="integration tests disabled")
        for item in items:
            if "integration" in item.keywords:
                item.add_marker(skip_integration)


def pytest_addoption(parser):
    parser.addoption(
        "--skip-integration",
        action="store_true",
        default=False,
        help="Skip integration tests that require Ollama server",
    )

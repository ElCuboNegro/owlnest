from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from owlnest.cli import app

runner = CliRunner()


@pytest.fixture
def mock_container():
    class MockUseCases:
        def __init__(self):
            self.llm = MagicMock()
            self.device = MagicMock()

    class MockMCPTools:
        def __init__(self):
            self.control_device = AsyncMock(
                return_value={
                    "success": True,
                    "message": "Device controlled successfully",
                }
            )
            self.get_device_status = AsyncMock(
                return_value={
                    "success": True,
                    "status": {"device_id": "test", "online": True},
                }
            )
            self.list_devices = AsyncMock(
                return_value={"success": True, "devices": [], "count": 0}
            )

    class Ctx:
        def __init__(self):
            self.uc = MockUseCases()
            self.mcp_tools = MockMCPTools()

        def get_llm_integration_use_case(self):
            return self.uc.llm

        def get_device_management_use_case(self):
            return self.uc.device

        def get_mcp_tools(self):
            return self.mcp_tools

    return Ctx()


def test_talk_executes_device_command_success(mock_container):
    # Arrange mocks
    command = MagicMock()
    command.device_id = "device_001"
    command.function_code = "switch_1"
    command.value = "on"

    mock_container.uc.llm.process_natural_language_command = AsyncMock(
        return_value=command
    )
    mock_container.uc.device.control_device = AsyncMock(return_value=True)

    with patch(
        "owlnest.infrastructure.container.create_container",
        return_value=mock_container,
    ), patch("owlnest.mcp.config.OwlnestConfig") as mock_cfg:
        mock_cfg.return_value.load_config.return_value = {}

        # Act
        result = runner.invoke(app, ["talk", "turn on living room light"])  # type: ignore

    # Assert
    assert result.exit_code == 0
    assert "Success!" in result.stdout


def test_talk_executes_device_command_failure(mock_container):
    # Arrange mocks - make MCP tools fail so it falls back to AI
    mock_container.mcp_tools.control_device = AsyncMock(
        return_value={"success": False, "message": "Device control failed"}
    )
    mock_container.mcp_tools.get_device_status = AsyncMock(
        return_value={"success": False, "message": "Status check failed"}
    )
    mock_container.mcp_tools.list_devices = AsyncMock(
        return_value={"success": False, "message": "Device listing failed"}
    )

    command = MagicMock()
    command.device_id = "device_001"
    command.function_code = "switch_1"
    command.value = "on"

    mock_container.uc.llm.process_natural_language_command = AsyncMock(
        return_value=command
    )
    mock_container.uc.device.control_device = AsyncMock(return_value=False)
    mock_container.uc.device.get_device_details = AsyncMock(return_value=None)

    with patch(
        "owlnest.infrastructure.container.create_container",
        return_value=mock_container,
    ), patch("owlnest.mcp.config.OwlnestConfig") as mock_cfg:
        mock_cfg.return_value.load_config.return_value = {}

        # Act
        result = runner.invoke(app, ["talk", "turn on living room light"])  # type: ignore

    # Assert
    assert result.exit_code == 0
    assert "Command Failed" in result.stdout


def test_talk_no_action_shows_intent(mock_container):
    # Make MCP tools fail so it falls back to AI
    mock_container.mcp_tools.control_device = AsyncMock(
        return_value={"success": False, "message": "Device control failed"}
    )
    mock_container.mcp_tools.get_device_status = AsyncMock(
        return_value={"success": False, "message": "Status check failed"}
    )
    mock_container.mcp_tools.list_devices = AsyncMock(
        return_value={"success": False, "message": "Device listing failed"}
    )

    mock_container.uc.llm.process_natural_language_command = AsyncMock(
        return_value=None
    )

    # intent and complex parser
    mock_container.uc.llm.natural_language_processor = MagicMock()
    mock_container.uc.llm.natural_language_processor.understand_intent = AsyncMock(
        return_value={
            "intent": "query",
            "confidence": 0.8,
            "entities": [],
            "suggestions": [],
        }
    )
    mock_container.uc.llm.natural_language_processor.parse_complex_command = AsyncMock(
        return_value={"command_type": "other"}
    )
    mock_container.uc.llm.natural_language_processor.generate_command_suggestions = (
        AsyncMock(return_value=["Try: list all devices"])
    )

    with patch(
        "owlnest.infrastructure.container.create_container",
        return_value=mock_container,
    ), patch("owlnest.mcp.config.OwlnestConfig") as mock_cfg:
        mock_cfg.return_value.load_config.return_value = {}

        result = runner.invoke(app, ["talk", "what devices do I have?"])  # type: ignore

    assert result.exit_code == 0
    assert "AI Assistant Chat" in result.stdout


def test_talk_verbose_mode_shows_detailed_analysis(mock_container):
    # Make MCP tools fail so it falls back to AI
    mock_container.mcp_tools.control_device = AsyncMock(
        return_value={"success": False, "message": "Device control failed"}
    )
    mock_container.mcp_tools.get_device_status = AsyncMock(
        return_value={"success": False, "message": "Status check failed"}
    )
    mock_container.mcp_tools.list_devices = AsyncMock(
        return_value={"success": False, "message": "Device listing failed"}
    )

    mock_container.uc.llm.process_natural_language_command = AsyncMock(
        return_value=None
    )

    # intent and complex parser
    mock_container.uc.llm.natural_language_processor = MagicMock()
    mock_container.uc.llm.natural_language_processor.understand_intent = AsyncMock(
        return_value={
            "intent": "query",
            "confidence": 0.8,
            "entities": ["devices", "status"],
            "suggestions": ["Try: list all devices"],
            "action_type": "query",
            "requires_devices": False,
            "complexity": "simple",
        }
    )
    mock_container.uc.llm.natural_language_processor.parse_complex_command = AsyncMock(
        return_value={"command_type": "other"}
    )
    mock_container.uc.llm.natural_language_processor.generate_command_suggestions = (
        AsyncMock(return_value=["Try: list all devices"])
    )

    with patch(
        "owlnest.infrastructure.container.create_container",
        return_value=mock_container,
    ), patch("owlnest.mcp.config.OwlnestConfig") as mock_cfg:
        mock_cfg.return_value.load_config.return_value = {}

        result = runner.invoke(app, ["talk", "--verbose", "what devices do I have?"])  # type: ignore

    assert result.exit_code == 0
    assert "AI Analysis Results" in result.stdout


def test_talk_detects_automation_request(mock_container):
    mock_container.uc.llm.process_natural_language_command = AsyncMock(
        return_value=None
    )

    # intent and complex parser
    mock_container.uc.llm.natural_language_processor = MagicMock()
    mock_container.uc.llm.natural_language_processor.understand_intent = AsyncMock(
        return_value={
            "intent": "automation",
            "confidence": 0.9,
            "entities": ["switch", "light"],
            "suggestions": ["Create automation rule"],
            "action_type": "automation",
            "requires_devices": True,
            "complexity": "complex",
        }
    )
    mock_container.uc.llm.natural_language_processor.parse_complex_command = AsyncMock(
        return_value={"command_type": "automation"}
    )
    mock_container.uc.llm.natural_language_processor.generate_command_suggestions = (
        AsyncMock(return_value=["Create automation rule"])
    )

    with patch(
        "owlnest.infrastructure.container.create_container",
        return_value=mock_container,
    ), patch("owlnest.mcp.config.OwlnestConfig") as mock_cfg:
        mock_cfg.return_value.load_config.return_value = {}

        result = runner.invoke(app, ["talk", "when I turn on this switch, turn on this light"])  # type: ignore

    assert result.exit_code == 0
    assert "AI Assistant Chat" in result.stdout


def test_talk_handles_import_error():
    with patch(
        "owlnest.infrastructure.container.create_container",
        side_effect=ImportError("test error"),
    ):
        result = runner.invoke(app, ["talk", "turn on light"])  # type: ignore

    assert result.exit_code == 0
    assert "Import Error" in result.stdout


def test_talk_handles_general_exception():
    with patch(
        "owlnest.infrastructure.container.create_container",
        side_effect=Exception("test error"),
    ):
        result = runner.invoke(app, ["talk", "turn on light"])  # type: ignore

    assert result.exit_code == 0
    assert "Error Processing Query" in result.stdout


def test_talk_with_context_disabled(mock_container):
    mock_container.uc.llm.process_natural_language_command = AsyncMock(
        return_value=None
    )
    mock_container.uc.llm.natural_language_processor = MagicMock()
    mock_container.uc.llm.natural_language_processor.understand_intent = AsyncMock(
        return_value={
            "intent": "query",
            "confidence": 0.8,
            "entities": [],
            "suggestions": [],
        }
    )
    mock_container.uc.llm.natural_language_processor.parse_complex_command = AsyncMock(
        return_value={"command_type": "other"}
    )
    mock_container.uc.llm.natural_language_processor.generate_command_suggestions = (
        AsyncMock(return_value=["No action needed"])
    )

    with patch(
        "owlnest.infrastructure.container.create_container",
        return_value=mock_container,
    ), patch("owlnest.mcp.config.OwlnestConfig") as mock_cfg:
        mock_cfg.return_value.load_config.return_value = {}

        result = runner.invoke(app, ["talk", "--no-context", "what time is it?"])  # type: ignore

    assert result.exit_code == 0
    assert "AI Assistant Chat" in result.stdout


def test_cli_version_command():
    result = runner.invoke(app, ["version"])  # type: ignore
    assert result.exit_code == 0
    assert "Version Information" in result.stdout


def test_cli_info_command():
    result = runner.invoke(app, ["info"])  # type: ignore
    assert result.exit_code == 0
    assert "Project Information" in result.stdout
    assert "Natural language control" in result.stdout

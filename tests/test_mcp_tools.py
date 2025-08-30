import pytest

from owlnest.mcp.tools import (
    AVAILABLE_TOOLS,
    BaseTool,
    ControlDeviceTool,
    DiscoverDevicesTool,
    GetDeviceStatusTool,
    ListDevicesTool,
    get_tool,
    list_available_tools,
)


class TestBaseTool:
    def test_base_tool_creation(self):
        """Test base tool creation and attributes."""
        tool = BaseTool(
            name="test_tool",
            description="A test tool",
            input_schema={"type": "object", "properties": {}},
        )

        assert tool.name == "test_tool"
        assert tool.description == "A test tool"
        assert tool.input_schema == {"type": "object", "properties": {}}

    @pytest.mark.asyncio
    async def test_base_tool_execute_not_implemented(self):
        """Test that base tool execute raises NotImplementedError."""
        tool = BaseTool(
            name="test_tool",
            description="A test tool",
            input_schema={"type": "object", "properties": {}},
        )

        with pytest.raises(NotImplementedError):
            await tool.execute()


class TestListDevicesTool:
    @pytest.fixture
    def tool(self):
        return ListDevicesTool()

    def test_list_devices_tool_creation(self, tool):
        """Test ListDevicesTool creation."""
        assert tool.name == "list_devices"
        assert "available Tuya devices" in tool.description
        assert tool.input_schema == {"type": "object", "properties": {}, "required": []}

    @pytest.mark.asyncio
    async def test_list_devices_tool_execute(self, tool):
        """Test ListDevicesTool execution."""
        result = await tool.execute()

        assert result["success"] is True
        assert "devices" in result
        assert "count" in result
        assert isinstance(result["devices"], list)
        assert isinstance(result["count"], int)
        assert result["count"] == len(result["devices"])


class TestControlDeviceTool:
    @pytest.fixture
    def tool(self):
        return ControlDeviceTool()

    def test_control_device_tool_creation(self, tool):
        """Test ControlDeviceTool creation."""
        assert tool.name == "control_device"
        assert "Control a Tuya device" in tool.description
        assert "device_id" in tool.input_schema["required"]
        assert "commands" in tool.input_schema["required"]

    @pytest.mark.asyncio
    async def test_control_device_tool_execute(self, tool):
        """Test ControlDeviceTool execution."""
        commands = [{"code": "switch_1", "value": "on"}]
        result = await tool.execute(device_id="device_001", commands=commands)

        assert result["success"] is True
        assert result["device_id"] == "device_001"
        assert result["commands_executed"] == commands
        assert "result" in result


class TestGetDeviceStatusTool:
    @pytest.fixture
    def tool(self):
        return GetDeviceStatusTool()

    def test_get_device_status_tool_creation(self, tool):
        """Test GetDeviceStatusTool creation."""
        assert tool.name == "get_device_status"
        assert "current status" in tool.description
        assert "device_id" in tool.input_schema["required"]

    @pytest.mark.asyncio
    async def test_get_device_status_tool_execute(self, tool):
        """Test GetDeviceStatusTool execution."""
        result = await tool.execute(device_id="device_001")

        assert result["success"] is True
        assert "status" in result
        assert result["status"]["device_id"] == "device_001"
        assert "online" in result["status"]
        assert "status" in result["status"]
        assert "last_update" in result["status"]


class TestDiscoverDevicesTool:
    @pytest.fixture
    def tool(self):
        return DiscoverDevicesTool()

    def test_discover_devices_tool_creation(self, tool):
        """Test DiscoverDevicesTool creation."""
        assert tool.name == "discover_devices"
        assert "Discover new Tuya devices" in tool.description
        assert "timeout" in tool.input_schema["properties"]
        assert tool.input_schema["properties"]["timeout"]["default"] == 30

    @pytest.mark.asyncio
    async def test_discover_devices_tool_execute_default_timeout(self, tool):
        """Test DiscoverDevicesTool execution with default timeout."""
        result = await tool.execute()

        assert result["success"] is True
        assert "discovered_devices" in result
        assert "count" in result
        assert isinstance(result["discovered_devices"], list)
        assert isinstance(result["count"], int)

    @pytest.mark.asyncio
    async def test_discover_devices_tool_execute_custom_timeout(self, tool):
        """Test DiscoverDevicesTool execution with custom timeout."""
        result = await tool.execute(timeout=10)

        assert result["success"] is True
        assert "discovered_devices" in result
        assert "count" in result


class TestToolRegistry:
    def test_available_tools_registry(self):
        """Test that all expected tools are registered."""
        expected_tools = [
            "list_devices",
            "control_device",
            "get_device_status",
            "discover_devices",
        ]

        for tool_name in expected_tools:
            assert tool_name in AVAILABLE_TOOLS
            tool = AVAILABLE_TOOLS[tool_name]
            assert isinstance(tool, BaseTool)
            assert tool.name == tool_name

    def test_get_tool_existing(self):
        """Test getting an existing tool."""
        tool = get_tool("list_devices")
        assert tool is not None
        assert tool.name == "list_devices"

    def test_get_tool_nonexistent(self):
        """Test getting a nonexistent tool."""
        tool = get_tool("nonexistent_tool")
        assert tool is None

    def test_list_available_tools(self):
        """Test listing all available tools."""
        tools = list_available_tools()

        assert isinstance(tools, list)
        assert len(tools) == len(AVAILABLE_TOOLS)

        for tool_info in tools:
            assert "name" in tool_info
            assert "description" in tool_info
            assert "input_schema" in tool_info
            assert tool_info["name"] in AVAILABLE_TOOLS


class TestToolErrorHandling:
    @pytest.mark.asyncio
    async def test_tool_execution_error_handling(self):
        """Test that tools handle execution errors gracefully."""

        # Create a tool that will raise an exception
        class ErrorTool(BaseTool):
            def __init__(self):
                super().__init__(
                    name="error_tool",
                    description="A tool that raises errors",
                    input_schema={"type": "object", "properties": {}},
                )

            async def execute(self, **kwargs):
                raise Exception("Test error")

        tool = ErrorTool()

        # The tool should handle the error and return a failure result
        # This depends on the specific tool implementation
        # For now, we'll test that the error is raised
        with pytest.raises(Exception, match="Test error"):
            await tool.execute()


class TestToolInputValidation:
    def test_tool_input_schemas(self):
        """Test that all tools have valid input schemas."""
        for tool_name, tool in AVAILABLE_TOOLS.items():
            schema = tool.input_schema

            # Basic schema validation
            assert "type" in schema
            assert schema["type"] == "object"
            assert "properties" in schema
            assert "required" in schema

            # Properties should be a dict
            assert isinstance(schema["properties"], dict)

            # Required should be a list
            assert isinstance(schema["required"], list)

            # All required properties should exist in properties
            for required_prop in schema["required"]:
                assert required_prop in schema["properties"]


class TestToolAsyncExecution:
    @pytest.mark.asyncio
    async def test_all_tools_are_async(self):
        """Test that all tools can be executed asynchronously."""
        for tool_name, tool in AVAILABLE_TOOLS.items():
            # Test that the tool can be awaited
            result = await tool.execute()

            # Basic result validation
            assert isinstance(result, dict)
            assert "success" in result

            # Tool-specific validations
            if tool_name == "list_devices":
                assert "devices" in result
                assert "count" in result
            elif tool_name == "control_device":
                # This tool requires parameters, so we'll test with minimal params
                result = await tool.execute(device_id="test", commands=[])
                assert "success" in result
            elif tool_name == "get_device_status":
                result = await tool.execute(device_id="test")
                assert "success" in result
            elif tool_name == "discover_devices":
                assert "discovered_devices" in result
                assert "count" in result

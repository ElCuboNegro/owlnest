"""
MCP Client for Owlnest.

This module implements the MCP client that can connect to MCP servers
and execute tools remotely.
"""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Any, Dict, List

from .models import MCPRequest

logger = logging.getLogger(__name__)


class OwlnestMCPClient:
    """MCP Client implementation for Owlnest."""

    def __init__(self, host: str = "localhost", port: int = 8000):
        self.host = host
        self.port = port
        self.reader = None
        self.writer = None
        self.connected = False
        self.message_id_counter = 0

    async def connect(self):
        """Connect to the MCP server."""
        try:
            self.reader, self.writer = await asyncio.open_connection(
                self.host, self.port
            )
            self.connected = True
            logger.info(f"Connected to MCP server at {self.host}:{self.port}")

            # Initialize the connection
            await self.initialize()

        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            raise

    async def disconnect(self):
        """Disconnect from the MCP server."""
        if self.writer:
            self.writer.close()
            await self.writer.wait_closed()

        self.connected = False
        self.reader = None
        self.writer = None
        logger.info("Disconnected from MCP server")

    async def initialize(self) -> Dict[str, Any]:
        """Initialize the MCP connection."""
        if not self.connected:
            raise ConnectionError("Not connected to server")

        request = MCPRequest(
            id=self._get_next_message_id(),
            method="initialize",
            params={
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "clientInfo": {"name": "owlnest-client", "version": "1.0.0"},
            },
        )

        response = await self._send_request(request)
        return response.get("result", {})

    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools on the server."""
        if not self.connected:
            raise ConnectionError("Not connected to server")

        request = MCPRequest(
            id=self._get_next_message_id(), method="tools/list", params={}
        )

        response = await self._send_request(request)
        return response.get("result", {}).get("tools", [])

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool on the server."""
        if not self.connected:
            raise ConnectionError("Not connected to server")

        request = MCPRequest(
            id=self._get_next_message_id(),
            method="tools/call",
            params={"name": name, "arguments": arguments},
        )

        response = await self._send_request(request)
        return response.get("result", {})

    async def ping(self) -> str:
        """Send a ping to the server."""
        if not self.connected:
            raise ConnectionError("Not connected to server")

        request = MCPRequest(id=self._get_next_message_id(), method="ping", params={})

        response = await self._send_request(request)
        return response.get("result", "pong")

    async def _send_request(self, request: MCPRequest) -> Dict[str, Any]:
        """Send a request to the server and wait for response."""
        if not self.connected:
            raise ConnectionError("Not connected to server")

        # Send request
        request_data = json.dumps(request.dict()).encode("utf-8")
        request_length = len(request_data).to_bytes(4, "big")

        self.writer.write(request_length + request_data)
        await self.writer.drain()

        # Wait for response
        response = await self._receive_response()

        if "error" in response:
            error = response["error"]
            raise Exception(
                f"MCP Error {error.get('code', 'unknown')}: {error.get('message', 'Unknown error')}"
            )

        return response

    async def _receive_response(self) -> Dict[str, Any]:
        """Receive a response from the server."""
        if not self.reader:
            raise ConnectionError("No reader available")

        # Read message length (4 bytes)
        length_bytes = await self.reader.readexactly(4)
        message_length = int.from_bytes(length_bytes, "big")

        # Read message content
        message_data = await self.reader.readexactly(message_length)
        message = json.loads(message_data.decode("utf-8"))

        logger.debug(f"Received response: {message}")
        return message

    def _get_next_message_id(self) -> str:
        """Get the next message ID."""
        self.message_id_counter += 1
        return str(self.message_id_counter)

    @asynccontextmanager
    async def connection(self):
        """Context manager for managing the connection."""
        try:
            await self.connect()
            yield self
        finally:
            await self.disconnect()

    async def execute_tool_chain(
        self, tool_calls: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Execute a chain of tool calls."""
        results = []

        for tool_call in tool_calls:
            try:
                name = tool_call["name"]
                arguments = tool_call.get("arguments", {})

                logger.info(f"Executing tool: {name} with arguments: {arguments}")
                result = await self.call_tool(name, arguments)
                results.append({"tool": name, "success": True, "result": result})

            except Exception as e:
                logger.error(
                    f"Error executing tool {tool_call.get('name', 'unknown')}: {e}"
                )
                results.append(
                    {
                        "tool": tool_call.get("name", "unknown"),
                        "success": False,
                        "error": str(e),
                    }
                )

        return results

    async def get_server_info(self) -> Dict[str, Any]:
        """Get server information."""
        try:
            tools = await self.list_tools()
            ping_result = await self.ping()

            return {
                "server": f"{self.host}:{self.port}",
                "connected": self.connected,
                "available_tools": len(tools),
                "ping": ping_result,
                "tools": tools,
            }
        except Exception as e:
            logger.error(f"Error getting server info: {e}")
            return {
                "server": f"{self.host}:{self.port}",
                "connected": False,
                "error": str(e),
            }


async def main():
    """Main function to test the MCP client."""
    client = OwlnestMCPClient()

    try:
        async with client.connection():
            # Get server info
            info = await client.get_server_info()
            print(f"Server Info: {json.dumps(info, indent=2)}")

            # List available tools
            tools = await client.list_tools()
            print(f"Available Tools: {json.dumps(tools, indent=2)}")

            # Test tool execution
            if tools:
                first_tool = tools[0]
                tool_name = first_tool["name"]

                if tool_name == "list_devices":
                    result = await client.call_tool(tool_name, {})
                    print(f"Tool Result: {json.dumps(result, indent=2)}")

    except Exception as e:
        logger.error(f"Client error: {e}")


if __name__ == "__main__":
    asyncio.run(main())

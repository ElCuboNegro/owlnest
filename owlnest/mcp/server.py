"""
MCP Server for Owlnest.

This module implements the MCP server that can handle requests
from AI assistants and other MCP-compatible clients.
"""

import asyncio
import json
import logging
import uuid
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional

from .tools import get_tool, list_available_tools

# Setup centralized logging
try:
    from ..logging_config import setup_logging

    setup_logging("DEBUG", enable_file_logging=True, enable_console_logging=True)
except ImportError:
    # Fallback to basic logging if config not available
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler("mcp_server.log")],
    )

logger = logging.getLogger(__name__)


class OwlnestMCPServer:
    """MCP Server implementation for Owlnest."""

    def __init__(self, host: str = "localhost", port: int = 8000):
        self.host = host
        self.port = port
        self.server = None
        self.clients = set()
        self.running = False
        logger.info(f"Initializing MCP Server on {host}:{port}")

    async def start(self):
        """Start the MCP server."""
        try:
            logger.info(f"Starting MCP Server on {self.host}:{self.port}")
            self.server = await asyncio.start_server(
                self.handle_client, self.host, self.port
            )

            self.running = True
            logger.info(f"MCP Server started successfully on {self.host}:{self.port}")
            logger.info("Server is ready to accept connections")

            async with self.server:
                await self.server.serve_forever()

        except Exception as e:
            logger.error(f"Failed to start MCP server: {e}")
            raise

    async def stop(self):
        """Stop the MCP server."""
        logger.info("Stopping MCP Server...")
        self.running = False
        if self.server:
            self.server.close()
            await self.server.wait_closed()
            logger.info("MCP Server stopped successfully")

    async def handle_client(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ):
        """Handle a new client connection."""
        client_id = str(uuid.uuid4())
        self.clients.add(client_id)
        client_addr = writer.get_extra_info("peername")

        logger.info(f"New client connected: {client_id} from {client_addr}")
        logger.info(f"Active clients: {len(self.clients)}")

        try:
            await self._handle_client_messages(client_id, reader, writer)
        except Exception as e:
            logger.error(f"Error handling client {client_id}: {e}")
        finally:
            self.clients.discard(client_id)
            writer.close()
            await writer.wait_closed()
            logger.info(
                f"Client {client_id} disconnected. Active clients: {len(self.clients)}"
            )

    async def _handle_client_messages(
        self, client_id: str, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ):
        """Handle messages from a specific client."""
        message_count = 0
        while self.running:
            try:
                # Read message length (4 bytes)
                length_bytes = await reader.readexactly(4)
                message_length = int.from_bytes(length_bytes, "big")
                logger.debug(
                    f"Client {client_id}: Message length: {message_length} bytes"
                )

                # Read message content
                message_data = await reader.readexactly(message_length)
                message = json.loads(message_data.decode("utf-8"))
                message_count += 1

                logger.info(
                    f"Client {client_id} (msg #{message_count}): Received {message.get('method', 'unknown')} request"
                )
                logger.debug(
                    f"Client {client_id}: Full message: {json.dumps(message, indent=2)}"
                )

                # Process message
                start_time = asyncio.get_event_loop().time()
                response = await self._process_message(message)
                processing_time = asyncio.get_event_loop().time() - start_time

                if response:
                    # Send response
                    response_data = json.dumps(response).encode("utf-8")
                    response_length = len(response_data).to_bytes(4, "big")
                    writer.write(response_length + response_data)
                    await writer.drain()

                    logger.info(
                        f"Client {client_id} (msg #{message_count}): Sent response in {processing_time:.3f}s"
                    )
                    logger.debug(
                        f"Client {client_id}: Response: {json.dumps(response, indent=2)}"
                    )

            except asyncio.IncompleteReadError:
                logger.info(f"Client {client_id}: Connection closed by client")
                break
            except Exception as e:
                logger.error(f"Error processing message from {client_id}: {e}")
                # Send error response
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32603,
                        "message": "Internal error",
                        "data": str(e),
                    },
                }
                error_data = json.dumps(error_response).encode("utf-8")
                error_length = len(error_data).to_bytes(4, "big")
                writer.write(error_length + error_data)
                await writer.drain()
                logger.error(
                    f"Client {client_id}: Sent error response: {error_response}"
                )

    async def _process_message(
        self, message: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Process an MCP message and return a response."""
        try:
            if "method" not in message:
                logger.warning("Invalid message received: missing 'method' field")
                return self._create_error_response(
                    message.get("id"),
                    -32600,
                    "Invalid Request",
                    "Missing 'method' field",
                )

            method = message["method"]
            message_id = message.get("id")
            params = message.get("params", {})

            logger.info(f"Processing MCP method: {method}")
            logger.debug(f"Method params: {json.dumps(params, indent=2)}")

            # Handle different MCP methods
            if method == "initialize":
                logger.info("Handling initialize request")
                return await self._handle_initialize(message_id, params)
            elif method == "tools/list":
                logger.info("Handling tools/list request")
                return await self._handle_tools_list(message_id, params)
            elif method == "tools/call":
                logger.info("Handling tools/call request")
                return await self._handle_tools_call(message_id, params)
            elif method == "ping":
                logger.debug("Handling ping request")
                return self._create_response(message_id, "pong")
            else:
                logger.warning(f"Unknown method requested: {method}")
                return self._create_error_response(
                    message_id,
                    -32601,
                    "Method not found",
                    f"Method '{method}' not implemented",
                )

        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return self._create_error_response(
                message.get("id"), -32603, "Internal error", str(e)
            )

    async def _handle_initialize(
        self, message_id: Any, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle MCP initialization."""
        logger.info("Initializing MCP client")
        logger.debug(f"Initialization params: {json.dumps(params, indent=2)}")

        response = self._create_response(
            message_id,
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "serverInfo": {"name": "owlnest-mcp", "version": "1.0.0"},
            },
        )
        logger.info("MCP client initialized successfully")
        return response

    async def _handle_tools_list(
        self, message_id: Any, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle tools listing request."""
        logger.info("Listing available tools")
        tools = list_available_tools()
        logger.info(f"Found {len(tools)} available tools")
        logger.debug(f"Available tools: {json.dumps(tools, indent=2)}")

        response = self._create_response(message_id, {"tools": tools})
        return response

    async def _handle_tools_call(
        self, message_id: Any, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle tool execution request."""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        logger.info(f"Executing tool: {tool_name}")
        logger.debug(f"Tool arguments: {json.dumps(arguments, indent=2)}")

        if not tool_name:
            logger.error("Tool execution failed: missing 'name' parameter")
            return self._create_error_response(
                message_id, -32602, "Invalid params", "Missing 'name' parameter"
            )

        tool = get_tool(tool_name)
        if not tool:
            logger.error(f"Tool execution failed: tool '{tool_name}' not found")
            return self._create_error_response(
                message_id, -32601, "Method not found", f"Tool '{tool_name}' not found"
            )

        try:
            logger.info(f"Executing tool '{tool_name}' with arguments: {arguments}")
            start_time = asyncio.get_event_loop().time()
            result = await tool.execute(**arguments)
            execution_time = asyncio.get_event_loop().time() - start_time

            logger.info(
                f"Tool '{tool_name}' executed successfully in {execution_time:.3f}s"
            )
            logger.debug(f"Tool '{tool_name}' result: {json.dumps(result, indent=2)}")

            response = self._create_response(
                message_id,
                {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]},
            )
            return response
        except Exception as e:
            logger.error(f"Error executing tool '{tool_name}': {e}")
            return self._create_error_response(
                message_id, -32603, "Internal error", f"Error executing tool: {str(e)}"
            )

    def _create_response(self, message_id: Any, result: Any) -> Dict[str, Any]:
        """Create a success response."""
        return {"jsonrpc": "2.0", "id": message_id, "result": result}

    def _create_error_response(
        self, message_id: Any, code: int, message: str, data: str = None
    ) -> Dict[str, Any]:
        """Create an error response."""
        error = {"code": code, "message": message}
        if data:
            error["data"] = data

        return {"jsonrpc": "2.0", "id": message_id, "error": error}

    async def broadcast_notification(self, method: str, params: Dict[str, Any] = None):
        """Broadcast a notification to all connected clients."""
        if not self.clients:
            logger.debug("No clients connected for broadcast")
            return

        logger.info(
            f"Broadcasting notification '{method}' to {len(self.clients)} clients"
        )
        logger.debug(f"Broadcast params: {json.dumps(params or {}, indent=2)}")

        # Note: This is a simplified implementation
        # In a real implementation, you'd need to track client writers

    @asynccontextmanager
    async def run_server(self):
        """Context manager for running the server."""
        try:
            await self.start()
            yield self
        finally:
            await self.stop()


async def main():
    """Main function to run the MCP server."""
    logger.info("Starting Owlnest MCP Server...")
    server = OwlnestMCPServer()

    try:
        await server.start()
    except KeyboardInterrupt:
        logger.info("Received shutdown signal, shutting down server...")
    finally:
        await server.stop()


if __name__ == "__main__":
    asyncio.run(main())

"""
MCP Protocol Models for Owlnest.

This module defines the data models used in the MCP protocol implementation.
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


class MCPMessageType(str, Enum):
    """MCP message types."""

    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"


class MCPRequest(BaseModel):
    """Base MCP request model."""

    jsonrpc: str = "2.0"
    id: Optional[Union[str, int]] = None
    method: str
    params: Optional[Dict[str, Any]] = None


class MCPResponse(BaseModel):
    """Base MCP response model."""

    jsonrpc: str = "2.0"
    id: Optional[Union[str, int]] = None
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None


class MCPNotification(BaseModel):
    """Base MCP notification model."""

    jsonrpc: str = "2.0"
    method: str
    params: Optional[Dict[str, Any]] = None


class TuyaDeviceInfo(BaseModel):
    """Tuya device information model."""

    device_id: str = Field(..., description="Unique device identifier")
    name: str = Field(..., description="Device name")
    device_type: str = Field(..., description="Type of device")
    online: bool = Field(..., description="Device online status")
    ip: Optional[str] = Field(None, description="Device IP address")
    local_key: Optional[str] = Field(None, description="Local encryption key")
    category: str = Field(..., description="Device category")
    functions: List[Dict[str, Any]] = Field(
        default_factory=list, description="Available functions"
    )
    status: Dict[str, Any] = Field(
        default_factory=dict, description="Current device status"
    )


class TuyaDeviceControl(BaseModel):
    """Tuya device control command model."""

    device_id: str = Field(..., description="Target device identifier")
    commands: List[Dict[str, Any]] = Field(..., description="Commands to execute")
    timeout: Optional[int] = Field(30, description="Command timeout in seconds")


class TuyaDeviceStatus(BaseModel):
    """Tuya device status response model."""

    device_id: str = Field(..., description="Device identifier")
    success: bool = Field(..., description="Operation success status")
    result: Optional[Dict[str, Any]] = Field(None, description="Operation result")
    error: Optional[str] = Field(None, description="Error message if any")


class MCPToolCall(BaseModel):
    """MCP tool call model."""

    name: str = Field(..., description="Tool name to call")
    arguments: Dict[str, Any] = Field(..., description="Tool arguments")


class MCPToolResult(BaseModel):
    """MCP tool result model."""

    content: List[Dict[str, Any]] = Field(..., description="Tool result content")
    is_error: bool = Field(False, description="Whether the result is an error")


class MCPResource(BaseModel):
    """MCP resource model."""

    uri: str = Field(..., description="Resource URI")
    name: str = Field(..., description="Resource name")
    description: Optional[str] = Field(None, description="Resource description")
    mime_type: str = Field(..., description="Resource MIME type")
    contents: Optional[bytes] = Field(None, description="Resource contents")


class MCPPrompt(BaseModel):
    """MCP prompt model."""

    role: str = Field(..., description="Prompt role (system, user, assistant)")
    content: str = Field(..., description="Prompt content")
    name: Optional[str] = Field(None, description="Prompt name")
    tool_calls: Optional[List[MCPToolCall]] = Field(
        None, description="Tool calls in prompt"
    )
    tool_results: Optional[List[MCPToolResult]] = Field(
        None, description="Tool results in prompt"
    )

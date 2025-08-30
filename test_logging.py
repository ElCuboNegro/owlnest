#!/usr/bin/env python3
"""
Test script to verify logging configuration is working.
"""

import logging

from logging_config import setup_logging


def test_logging():
    """Test all logging levels and components."""
    print("Setting up logging...")
    setup_logging("DEBUG", enable_file_logging=True, enable_console_logging=True)

    # Test different loggers
    cli_logger = logging.getLogger("owlnest.cli")
    mcp_server_logger = logging.getLogger("owlnest.mcp.server")
    mcp_tools_logger = logging.getLogger("owlnest.mcp.tools")
    ollama_logger = logging.getLogger("owlnest.infrastructure.llm_adapters")

    print("\nTesting CLI logger...")
    cli_logger.debug("CLI debug message")
    cli_logger.info("CLI info message")
    cli_logger.warning("CLI warning message")
    cli_logger.error("CLI error message")

    print("\nTesting MCP Server logger...")
    mcp_server_logger.debug("MCP Server debug message")
    mcp_server_logger.info("MCP Server info message")
    mcp_server_logger.warning("MCP Server warning message")
    mcp_server_logger.error("MCP Server error message")

    print("\nTesting MCP Tools logger...")
    mcp_tools_logger.debug("MCP Tools debug message")
    mcp_tools_logger.info("MCP Tools info message")
    mcp_tools_logger.warning("MCP Tools warning message")
    mcp_tools_logger.error("MCP Tools error message")

    print("\nTesting Ollama logger...")
    ollama_logger.debug("Ollama debug message")
    ollama_logger.info("Ollama info message")
    ollama_logger.warning("Ollama warning message")
    ollama_logger.error("Ollama error message")

    print("\nLogging test completed!")
    print("Check the 'logs' directory for log files.")


if __name__ == "__main__":
    test_logging()

"""
Logging configuration for Owlnest.

This module provides centralized logging configuration for all components.
"""

import glob
import logging
import os
from datetime import datetime

# Global flag to track if logging has been configured
_logging_configured = False


def cleanup_old_logs(
    log_dir: str, max_executions: int = 3, dry_run: bool = False
) -> None:
    """
    Clean up old log files, keeping only the last N executions.

    Args:
        log_dir: Directory containing log files
        max_executions: Maximum number of executions to keep (default: 3)
        dry_run: If True, only show what would be deleted without actually deleting
    """
    if not os.path.exists(log_dir):
        return

    # Get all log files with timestamps
    log_files = glob.glob(os.path.join(log_dir, "*.log"))

    # Group files by timestamp (format: component_YYYYMMDD_HHMMSS.log)
    executions = {}
    for log_file in log_files:
        filename = os.path.basename(log_file)
        if filename == ".gitkeep":
            continue

        # Extract timestamp from filename
        parts = filename.split("_")
        if len(parts) >= 3:
            try:
                timestamp = f"{parts[-2]}_{parts[-1].replace('.log', '')}"
                if timestamp not in executions:
                    executions[timestamp] = []
                executions[timestamp].append(log_file)
            except (IndexError, ValueError):
                continue

    # Sort executions by timestamp and keep only the most recent ones
    sorted_executions = sorted(executions.keys(), reverse=True)
    executions_to_remove = sorted_executions[max_executions:]

    # Remove old execution log files
    for execution in executions_to_remove:
        for log_file in executions[execution]:
            if dry_run:
                print(f"Would remove: {log_file}")
            else:
                try:
                    os.remove(log_file)
                    print(f"Removed old log file: {log_file}")
                except OSError as e:
                    print(f"Warning: Could not remove log file {log_file}: {e}")


def setup_logging(
    log_level: str = "INFO",
    log_dir: str = "logs",
    enable_file_logging: bool = True,
    enable_console_logging: bool = True,
    max_executions: int = 3,
):
    """
    Setup logging configuration for all Owlnest components.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_dir: Directory to store log files
        enable_file_logging: Whether to log to files
        enable_console_logging: Whether to log to console
        max_executions: Maximum number of executions to keep (default: 3)
    """
    global _logging_configured

    # Only configure once to avoid conflicts
    if _logging_configured:
        return

    _logging_configured = True

    # Create logs directory if it doesn't exist
    if enable_file_logging and not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # Clean up old log files before creating new ones
    if enable_file_logging:
        cleanup_old_logs(log_dir, max_executions)

    # Convert string level to logging constant
    level = getattr(logging, log_level.upper(), logging.INFO)

    # Create formatters
    detailed_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
    )
    simple_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Configure root logger for console output only
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Only add console handler if it doesn't exist
    if not any(isinstance(h, logging.StreamHandler) for h in root_logger.handlers):
        if enable_console_logging:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(level)
            console_handler.setFormatter(simple_formatter)
            root_logger.addHandler(console_handler)

    # Create separate loggers for each component with their own file handlers
    if enable_file_logging:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # CLI logger
        cli_logger = logging.getLogger("owlnest.cli")
        cli_logger.setLevel(level)
        cli_logger.propagate = False  # Don't propagate to root logger

        # Only add file handler if it doesn't exist
        if not any(isinstance(h, logging.FileHandler) for h in cli_logger.handlers):
            cli_handler = logging.FileHandler(
                os.path.join(log_dir, f"cli_{timestamp}.log")
            )
            cli_handler.setLevel(level)
            cli_handler.setFormatter(detailed_formatter)
            cli_logger.addHandler(cli_handler)

        # MCP Server logger
        mcp_server_logger = logging.getLogger("owlnest.mcp.server")
        mcp_server_logger.setLevel(level)
        mcp_server_logger.propagate = False

        if not any(
            isinstance(h, logging.FileHandler) for h in mcp_server_logger.handlers
        ):
            mcp_server_handler = logging.FileHandler(
                os.path.join(log_dir, f"mcp_server_{timestamp}.log")
            )
            mcp_server_handler.setLevel(level)
            mcp_server_handler.setFormatter(detailed_formatter)
            mcp_server_logger.addHandler(mcp_server_handler)

        # MCP Tools logger
        mcp_tools_logger = logging.getLogger("owlnest.mcp.tools")
        mcp_tools_logger.setLevel(level)
        mcp_tools_logger.propagate = False

        if not any(
            isinstance(h, logging.FileHandler) for h in mcp_tools_logger.handlers
        ):
            mcp_tools_handler = logging.FileHandler(
                os.path.join(log_dir, f"mcp_tools_{timestamp}.log")
            )
            mcp_tools_handler.setLevel(level)
            mcp_tools_handler.setFormatter(detailed_formatter)
            mcp_tools_logger.addHandler(mcp_tools_handler)

        # Ollama integration logger
        ollama_logger = logging.getLogger("OllamaLLMAdapter")
        ollama_logger.setLevel(level)
        ollama_logger.propagate = False

        if not any(isinstance(h, logging.FileHandler) for h in ollama_logger.handlers):
            ollama_handler = logging.FileHandler(
                os.path.join(log_dir, f"ollama_{timestamp}.log")
            )
            ollama_handler.setLevel(level)
            ollama_handler.setFormatter(detailed_formatter)
            ollama_logger.addHandler(ollama_handler)

        # Also configure the module-level logger for backward compatibility
        ollama_module_logger = logging.getLogger("owlnest.infrastructure.llm_adapters")
        ollama_module_logger.setLevel(level)
        ollama_module_logger.propagate = False

        if not any(
            isinstance(h, logging.FileHandler) for h in ollama_module_logger.handlers
        ):
            ollama_module_handler = logging.FileHandler(
                os.path.join(log_dir, f"ollama_module_{timestamp}.log")
            )
            ollama_module_handler.setLevel(level)
            ollama_module_handler.setFormatter(detailed_formatter)
            ollama_module_logger.addHandler(ollama_module_handler)

        # Application use cases logger
        use_cases_logger = logging.getLogger("owlnest.application.use_cases")
        use_cases_logger.setLevel(level)
        use_cases_logger.propagate = False

        if not any(
            isinstance(h, logging.FileHandler) for h in use_cases_logger.handlers
        ):
            use_cases_handler = logging.FileHandler(
                os.path.join(log_dir, f"use_cases_{timestamp}.log")
            )
            use_cases_handler.setLevel(level)
            use_cases_handler.setFormatter(detailed_formatter)
            use_cases_logger.addHandler(use_cases_handler)

    logging.info(
        f"Logging configured - Level: {log_level}, File logging: {enable_file_logging}, Console logging: {enable_console_logging}"
    )


def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name."""
    return logging.getLogger(name)


# Default configuration
if __name__ == "__main__":
    setup_logging("DEBUG", enable_file_logging=True, enable_console_logging=True)

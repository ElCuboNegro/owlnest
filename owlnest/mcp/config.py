"""
Configuration management for Owlnest MCP.

This module handles all configuration-related operations including
file management, user input, and validation.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict

from rich.console import Console
from rich.panel import Panel

logger = logging.getLogger(__name__)


class OwlnestConfig:
    """Configuration manager for Owlnest MCP."""

    def __init__(self, console: Console):
        self.console = console
        self.config_file = self._get_config_file_path()

    def _get_config_file_path(self) -> Path:
        """Get the configuration file path."""
        return Path.home() / ".owlnest" / "mcp_config.json"

    def get_config_file(self) -> Path:
        """Get the configuration file path and ensure it exists."""
        self.config_file.parent.mkdir(parents=True, exist_ok=True)

        # Create default config if it doesn't exist
        if not self.config_file.exists():
            default_config = self._create_initial_config()
            self._save_config(default_config)
            self.console.print(
                f"[green]✓ Created configuration file at: {self.config_file}[/green]"
            )

        return self.config_file

    def _create_initial_config(self) -> Dict[str, Any]:
        """Create initial configuration by asking user for required information."""
        self.console.print(
            Panel(
                "[bold blue]Welcome to Owlnest![/bold blue]\n\n"
                "Let's set up your configuration. You'll need:\n"
                "• Ollama server URL\n"
                "• Tuya IoT Platform credentials\n\n"
                "[yellow]Press Enter to use defaults where available[/yellow]",
                title="Initial Setup",
            )
        )

        # MCP Server settings
        self.console.print("\n[bold cyan]MCP Server Settings:[/bold cyan]")
        host = (
            self.console.input("Host to bind to [default: localhost]: ").strip()
            or "localhost"
        )
        port_input = (
            self.console.input("Port to bind to [default: 8000]: ").strip() or "8000"
        )
        port = int(port_input)

        # Ollama settings
        self.console.print("\n[bold cyan]Ollama Settings:[/bold cyan]")
        ollama_url = (
            self.console.input(
                "Ollama server URL [default: http://localhost:11434]: "
            ).strip()
            or "http://localhost:11434"
        )

        # Tuya settings
        self.console.print("\n[bold cyan]Tuya IoT Platform Settings:[/bold cyan]")
        tuya_access_id = self.console.input("Tuya Access ID: ").strip()
        tuya_access_key = self.console.input("Tuya Access Key: ").strip()
        tuya_endpoint = (
            self.console.input(
                "Tuya endpoint [default: https://openapi.tuyaus.com]: "
            ).strip()
            or "https://openapi.tuyaus.com"
        )

        if not tuya_access_id or not tuya_access_key:
            self.console.print(
                "[red]⚠ Tuya credentials are required for device control![/red]"
            )
            self.console.print(
                "You can set them later with: owlnest mcp config --set-tuya-credentials"
            )

        config = {
            "host": host,
            "port": port,
            "ollama": {"url": ollama_url},
            "tuya": {
                "access_id": tuya_access_id,
                "access_key": tuya_access_key,
                "endpoint": tuya_endpoint,
            },
            "auto_create": True,
            "created_at": str(Path().cwd()),
        }

        self.console.print("\n[green]✓ Configuration created successfully![/green]")
        return config

    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        config_file = self.get_config_file()

        try:
            with open(config_file, "r") as f:
                config_data = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            # Fallback to default config if file is corrupted
            config_data = self._get_default_config()
            self.console.print(
                "[yellow]⚠ Configuration file corrupted, using defaults[/yellow]"
            )

        # Ensure all required keys exist
        config_data = self._ensure_config_completeness(config_data)

        return config_data

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration values."""
        return {
            "host": "localhost",
            "port": 8000,
            "ollama": {"url": "http://localhost:11434"},
            "tuya": {
                "access_id": "",
                "access_key": "",
                "endpoint": "https://openapi.tuyaus.com",
            },
        }

    def _ensure_config_completeness(
        self, config_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Ensure all required configuration keys exist."""
        default_config = self._get_default_config()

        # Merge with defaults to ensure all keys exist
        for key, default_value in default_config.items():
            if key not in config_data:
                config_data[key] = default_value
            elif isinstance(default_value, dict) and isinstance(config_data[key], dict):
                # Recursively ensure nested dicts are complete
                for nested_key, nested_default in default_value.items():
                    if nested_key not in config_data[key]:
                        config_data[key][nested_key] = nested_default

        return config_data

    def save_config(self, config_data: Dict[str, Any]):
        """Save configuration to file."""
        config_file = self.get_config_file()

        with open(config_file, "w") as f:
            json.dump(config_data, f, indent=2)

    def _save_config(self, config_data: Dict[str, Any]):
        """Internal method to save configuration."""
        with open(self.config_file, "w") as f:
            json.dump(config_data, f, indent=2)

    def get_server_config(self) -> Dict[str, Any]:
        """Get server-specific configuration."""
        config = self.load_config()
        return {"host": config["host"], "port": config["port"]}

    def get_ollama_config(self) -> Dict[str, Any]:
        """Get Ollama-specific configuration."""
        config = self.load_config()
        return config.get("ollama", {})

    def get_tuya_config(self) -> Dict[str, Any]:
        """Get Tuya-specific configuration."""
        config = self.load_config()
        return config.get("tuya", {})

    def update_config(self, updates: Dict[str, Any]):
        """Update configuration with new values."""
        config = self.load_config()

        # Handle nested updates
        for key, value in updates.items():
            if (
                isinstance(value, dict)
                and key in config
                and isinstance(config[key], dict)
            ):
                config[key].update(value)
            else:
                config[key] = value

        self.save_config(config)

    def validate_config(self) -> bool:
        """Validate the current configuration."""
        config = self.load_config()

        # Check required fields
        required_fields = ["host", "port"]
        for field in required_fields:
            if field not in config:
                self.console.print(f"[red]Missing required field: {field}[/red]")
                return False

        # Check Tuya credentials
        tuya_config = config.get("tuya", {})
        if not tuya_config.get("access_id") or not tuya_config.get("access_key"):
            self.console.print("[yellow]⚠ Tuya credentials not configured[/yellow]")
            self.console.print(
                "Device control will not work without proper credentials"
            )

        return True

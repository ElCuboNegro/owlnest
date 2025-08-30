"""
MCP CLI for Owlnest.

This module provides a command-line interface for interacting with
the MCP server and client functionality.
"""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from .client import OwlnestMCPClient
from .config import OwlnestConfig
from .server import OwlnestMCPServer
from .tools import list_available_tools

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Typer app
app = typer.Typer(
    name="owlnest-mcp",
    help="MCP (Model Context Protocol) CLI for Owlnest",
    add_completion=False,
)

# Initialize Rich console
console = Console()


@app.command()
def server(
    host: Optional[str] = typer.Option(
        None, "--host", "-h", help="Host to bind to (defaults to config)"
    ),
    port: Optional[int] = typer.Option(
        None, "--port", "-p", help="Port to bind to (defaults to config)"
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose logging"
    ),
):
    """Start the MCP server."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load config if no explicit values provided
    if host is None or port is None:
        config = OwlnestConfig(console)
        config_data = config.get_server_config()
        host = host or config_data["host"]
        port = port or config_data["port"]

    console.print(
        Panel.fit(
            f"[bold blue]Starting Owlnest MCP Server[/bold blue]\n"
            f"Host: {host}\n"
            f"Port: {port}",
            title="Server Configuration",
        )
    )

    async def run_server():
        server_instance = OwlnestMCPServer(host=host, port=port)
        try:
            await server_instance.start()
        except KeyboardInterrupt:
            console.print("\n[yellow]Shutting down server...[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Server error: {e}[/red]")
            sys.exit(1)
        finally:
            await server_instance.stop()

    asyncio.run(run_server())


@app.command()
def client(
    host: Optional[str] = typer.Option(
        None, "--host", "-h", help="MCP server host (defaults to config)"
    ),
    port: Optional[int] = typer.Option(
        None, "--port", "-p", help="MCP server port (defaults to config)"
    ),
    command: Optional[str] = typer.Argument(None, help="Command to execute"),
):
    """Connect to an MCP server and execute commands."""
    # Load config if no explicit values provided
    if host is None or port is None:
        config_data = load_config()
        host = host or config_data["host"]
        port = port or config_data["port"]

    async def run_client():
        client_instance = OwlnestMCPClient(host=host, port=port)

        try:
            async with client_instance.connection():
                if command:
                    await execute_command(client_instance, command)
                else:
                    await interactive_mode(client_instance)

        except ConnectionError as e:
            console.print(f"[red]Connection failed: {e}[/red]")
            sys.exit(1)
        except Exception as e:
            console.print(f"[red]Client error: {e}[/red]")
            sys.exit(1)

    asyncio.run(run_client())


@app.command()
def tools():
    """List available MCP tools."""
    tools_list = list_available_tools()

    table = Table(title="Available MCP Tools")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Description", style="white")
    table.add_column("Input Schema", style="green")

    for tool in tools_list:
        schema_str = json.dumps(tool["input_schema"], indent=2)
        table.add_row(tool["name"], tool["description"], schema_str)

    console.print(table)


@app.command()
def where():
    """Show configuration file location."""
    config_file = get_config_file()
    console.print(
        Panel(
            f"[bold blue]Configuration File Location[/bold blue]\n\n"
            f"Path: {config_file}\n"
            f"Directory: {config_file.parent}\n\n"
            f"[yellow]Note: Configuration is automatically created on first run[/yellow]",
            title="Config Location",
        )
    )


@app.command()
def test(
    host: Optional[str] = typer.Option(
        None, "--host", "-h", help="MCP server host (defaults to config)"
    ),
    port: Optional[int] = typer.Option(
        None, "--port", "-p", help="MCP server port (defaults to config)"
    ),
):
    """Test the MCP connection and available tools."""
    # Load config if no explicit values provided
    if host is None or port is None:
        config_data = load_config()
        host = host or config_data["host"]
        port = port or config_data["port"]

    async def run_test():
        client_instance = OwlnestMCPClient(host=host, port=port)

        try:
            async with client_instance.connection():
                console.print("[bold green]✓ Connected to MCP server[/bold green]")

                # Test ping
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console,
                ) as progress:
                    task = progress.add_task("Testing ping...", total=None)
                    ping_result = await client_instance.ping()
                    progress.update(task, description=f"Ping result: {ping_result}")

                # Test tools listing
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console,
                ) as progress:
                    task = progress.add_task("Listing tools...", total=None)
                    tools = await client_instance.list_tools()
                    progress.update(task, description=f"Found {len(tools)} tools")

                # Test tool execution
                if tools:
                    first_tool = tools[0]
                    tool_name = first_tool["name"]

                    with Progress(
                        SpinnerColumn(),
                        TextColumn("[progress.description]{task.description}"),
                        console=console,
                    ) as progress:
                        task = progress.add_task(
                            f"Testing tool: {tool_name}...", total=None
                        )
                        result = await client_instance.call_tool(tool_name, {})
                        progress.update(task, description="Tool executed successfully")

                    console.print("\n[bold green]✓ All tests passed![/bold green]")
                    console.print("\nTool execution result:")
                    console.print(Panel(json.dumps(result, indent=2), title="Result"))
                else:
                    console.print("[yellow]⚠ No tools available for testing[/yellow]")

        except Exception as e:
            console.print(f"[red]✗ Test failed: {e}[/red]")
            sys.exit(1)

    asyncio.run(run_test())


async def execute_command(client: OwlnestMCPClient, command: str):
    """Execute a specific command on the MCP client."""
    try:
        if command == "info":
            info = await client.get_server_info()
            console.print(Panel(json.dumps(info, indent=2), title="Server Info"))

        elif command == "tools":
            tools = await client.list_tools()
            table = Table(title="Available Tools")
            table.add_column("Name", style="cyan")
            table.add_column("Description", style="white")

            for tool in tools:
                table.add_row(tool["name"], tool["description"])

            console.print(table)

        elif command == "ping":
            result = await client.ping()
            console.print(f"[green]Ping: {result}[/green]")

        else:
            console.print(f"[red]Unknown command: {command}[/red]")
            console.print("Available commands: info, tools, ping")

    except Exception as e:
        console.print(f"[red]Error executing command: {e}[/red]")


async def interactive_mode(client: OwlnestMCPClient):
    """Run the client in interactive mode."""
    console.print("[bold blue]Interactive MCP Client Mode[/bold blue]")
    console.print("Type 'help' for available commands, 'quit' to exit")

    while True:
        try:
            command = console.input("\n[cyan]mcp>[/cyan] ").strip()

            if command.lower() in ["quit", "exit", "q"]:
                break
            elif command.lower() == "help":
                console.print(
                    """
Available commands:
  info    - Show server information
  tools   - List available tools
  ping    - Test server connection
  quit    - Exit interactive mode
                """
                )
            else:
                await execute_command(client, command)

        except KeyboardInterrupt:
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")

    console.print("[yellow]Goodbye![/yellow]")


def get_config_file() -> Path:
    """Get the configuration file path and ensure it exists."""
    config_file = Path.home() / ".owlnest" / "mcp_config.json"
    config_file.parent.mkdir(parents=True, exist_ok=True)

    # Create default config if it doesn't exist
    if not config_file.exists():
        default_config = create_initial_config()
        with open(config_file, "w") as f:
            json.dump(default_config, f, indent=2)
        console.print(f"[green]✓ Created configuration file at: {config_file}[/green]")

    return config_file


def create_initial_config() -> Dict[str, Any]:
    """Create initial configuration by asking user for required information."""
    console.print(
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
    console.print("\n[bold cyan]MCP Server Settings:[/bold cyan]")
    host = (
        console.input("Host to bind to [default: localhost]: ").strip() or "localhost"
    )
    port_input = console.input("Port to bind to [default: 8000]: ").strip() or "8000"
    port = int(port_input)

    # Ollama settings
    console.print("\n[bold cyan]Ollama Settings:[/bold cyan]")
    ollama_url = (
        console.input("Ollama server URL [default: http://localhost:11434]: ").strip()
        or "http://localhost:11434"
    )

    # Tuya settings
    console.print("\n[bold cyan]Tuya IoT Platform Settings:[/bold cyan]")
    tuya_access_id = console.input("Tuya Access ID: ").strip()
    tuya_access_key = console.input("Tuya Access Key: ").strip()
    tuya_endpoint = (
        console.input("Tuya endpoint [default: https://openapi.tuyaus.com]: ").strip()
        or "https://openapi.tuyaus.com"
    )

    if not tuya_access_id or not tuya_access_key:
        console.print("[red]⚠ Tuya credentials are required for device control![/red]")
        console.print(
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

    console.print("\n[green]✓ Configuration created successfully![/green]")
    return config


def load_config() -> Dict[str, Any]:
    """Load configuration from file."""
    config_file = get_config_file()

    try:
        with open(config_file, "r") as f:
            config_data = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        # Fallback to default config if file is corrupted
        config_data = get_default_config()
        console.print("[yellow]⚠ Configuration file corrupted, using defaults[/yellow]")

    # Ensure all required keys exist
    config_data = ensure_config_completeness(config_data)

    return config_data


def get_default_config() -> Dict[str, Any]:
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


def ensure_config_completeness(config_data: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure all required configuration keys exist."""
    default_config = get_default_config()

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


def save_config(config_data: Dict[str, Any]):
    """Save configuration to file."""
    config_file = get_config_file()

    with open(config_file, "w") as f:
        json.dump(config_data, f, indent=2)


@app.command()
def config(
    show: bool = typer.Option(False, "--show", "-s", help="Show current configuration"),
    set_host: Optional[str] = typer.Option(None, "--set-host", help="Set default host"),
    set_port: Optional[int] = typer.Option(None, "--set-port", help="Set default port"),
):
    """Manage MCP configuration."""
    config_data = load_config()

    if set_host:
        config_data["host"] = set_host
        console.print(f"[green]Set default host to: {set_host}[/green]")

    if set_port:
        config_data["port"] = set_port
        console.print(f"[green]Set default port to: {set_port}[/green]")

    if set_host or set_port:
        save_config(config_data)

    if show or not (set_host or set_port):
        config_file = get_config_file()
        console.print(
            Panel(
                f"Host: {config_data['host']}\n"
                f"Port: {config_data['port']}\n"
                f"Config file: {config_file}",
                title="MCP Configuration",
            )
        )


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()

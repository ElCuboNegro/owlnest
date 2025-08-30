"""
Main CLI for Owlnest.

This module provides the main command-line interface for the Owlnest project.
"""

import asyncio
import logging
from datetime import datetime
from typing import Any, Dict, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

# Setup centralized logging
try:
    from .logging_config import setup_logging

    setup_logging("DEBUG", enable_file_logging=True, enable_console_logging=True)
except ImportError:
    # Fallback to basic logging if config not available
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler("cli.log")],
    )

logger = logging.getLogger(__name__)

# Initialize Typer app
app = typer.Typer(
    name="owlnest", help="Owlnest - Tuya Home Automation with MCP", add_completion=False
)

# Initialize Rich console
console = Console()

# Note: MCP commands are now accessed through the container
# This maintains proper hexagonal architecture separation


@app.command()
def version():
    """Show version information."""
    from . import __version__

    console.print(
        Panel(
            f"Owlnest v{__version__}\n" "Tuya Home Automation with MCP",
            title="Version Information",
        )
    )


@app.command()
def info():
    """Show project information."""
    console.print(
        Panel(
            "[bold blue]Owlnest[/bold blue]\n\n"
            "A comprehensive home automation solution that integrates Tuya devices "
            "with the Model Context Protocol (MCP) for AI assistant integration.\n\n"
            "[bold]Features:[/bold]\n"
            "• Tuya device management and control\n"
            "• MCP server and client implementation\n"
            "• Rich CLI interface\n"
            "• Tool-based automation\n"
            "• Natural language control\n\n"
            "[bold]Use 'owlnest mcp --help' for MCP-specific commands[/bold]\n"
            "[bold]Use 'owlnest talk \"your command\"' for natural language control[/bold]",
            title="Project Information",
        )
    )


@app.command()
def talk(
    query: str = typer.Argument(
        ..., help="Natural language query to control your smart home"
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose output"
    ),
    context: bool = typer.Option(
        True,
        "--context/--no-context",
        help="Include device context for better understanding",
    ),
):
    """Send natural language queries to control your smart home using AI assistant chat."""
    asyncio.run(_process_talk_command(query, verbose, context))


async def _process_talk_command(query: str, verbose: bool, context: bool):
    """Process the talk command asynchronously with assistant chat approach."""
    logger.info(f"Starting talk command processing for query: '{query}'")
    logger.debug(f"Talk command parameters - verbose: {verbose}, context: {context}")

    try:
        from .infrastructure.container import create_container
        from .mcp.config import OwlnestConfig

        logger.info("Loading configuration and creating container")
        config_manager = OwlnestConfig(console)
        config = config_manager.load_config()
        # Default to Ollama if no provider configured
        llm_cfg = config.get("llm", {}) or {}
        if not llm_cfg.get("provider"):
            llm_cfg["provider"] = "ollama"
            config["llm"] = llm_cfg
            logger.info("Set default LLM provider to 'ollama'")

        # Ensure ollama config exists
        if "ollama" not in config:
            config["ollama"] = {}
        if "model" not in config["ollama"]:
            config["ollama"]["model"] = "gpt-oss:20b"
            logger.info("Set default Ollama model to 'gpt-oss:20b'")
        if "timeout" not in config["ollama"]:
            config["ollama"]["timeout"] = 120
            logger.info("Set default Ollama timeout to 120 seconds")
        container = create_container(config)
        logger.info("Container created successfully")

        # Ensure MCP server is running before proceeding
        logger.info("Ensuring MCP server is running")
        await _ensure_mcp_server_running(config)

        # Get LLM services
        logger.info("Getting LLM services from container")
        llm_use_case = container.get_llm_integration_use_case()
        device_management = container.get_device_management_use_case()
        logger.info("Successfully retrieved services from container")

        # Announce which LLM provider is active
        provider = (config.get("llm", {}) or {}).get("provider", "ollama")
        logger.info(f"Active LLM provider: {provider}")
        provider_panel = Panel(
            f"[cyan]LLM Provider:[/cyan] {provider}",
            title="Configuration",
        )
        console.print(provider_panel)

        console.print(
            Panel(
                f"[bold blue]Processing Query[/bold blue]\n\n"
                f"[cyan]Query:[/cyan] {query}\n\n"
                f"[yellow]Analyzing with AI Assistant...[/yellow]",
                title="AI Assistant Chat",
            )
        )

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Processing with AI assistant...", total=None)

            # Gather context if needed
            if context:
                logger.info("Gathering device context as requested")
                progress.update(task, description="Gathering device context...")
                device_context = await _gather_device_context(device_management)
                logger.debug(f"Device context gathered: {device_context}")
            else:
                logger.info("Skipping device context gathering")
                device_context = {}

            # Process with Ollama + MCP
            logger.info("Starting Ollama + MCP processing")
            progress.update(task, description="Processing with Ollama + MCP...")
            result = await _process_with_ollama_mcp(
                llm_use_case, query, device_context, verbose, container
            )

            if result:
                logger.info("Got result from Ollama + MCP processing")
                _show_result(result, verbose)
            else:
                logger.info("No result from Ollama + MCP processing")
                _show_no_action_result(query, verbose)

    except ImportError as e:
        logger.error(f"Import error occurred: {e}")
        console.print(
            Panel(
                f"[bold red]Import Error[/bold red]\n\n"
                f"Could not import required modules: {e}\n\n"
                f"Please ensure all dependencies are installed.",
                title="Configuration Error",
            )
        )
    except Exception as e:
        console.print(
            Panel(
                f"[bold red]Error Processing Query[/bold red]\n\n"
                f"An unexpected error occurred: {e}\n\n"
                f"Please check your configuration and try again.",
                title="Error",
            )
        )


async def _process_with_ollama_mcp(
    llm_use_case, query: str, device_context: Dict[str, Any], verbose: bool, container
) -> Optional[Dict[str, Any]]:
    """Process query using Ollama LLM that can call MCP tools."""
    logger.info(f"Starting Ollama + MCP processing for query: '{query}'")
    logger.debug(f"Device context: {device_context}")

    try:
        # Let Ollama process the query - it should use MCP tools for device operations
        logger.info("Calling Ollama to process natural language command")
        command = await llm_use_case.process_natural_language_command(query)
        logger.debug(f"Ollama returned command: {command}")

        if command:
            logger.info("Ollama returned a device command, executing via MCP tool")
            # Ollama returned a device command, execute it via MCP tool
            try:
                from .mcp.tools import get_tool

                logger.info("Getting control_device tool from MCP")
                control = get_tool("control_device")
                if not control:
                    logger.error("control_device tool not found in MCP tools")
                    raise Exception("control_device tool not available")

                payload = [{"code": command.function_code, "value": command.value}]
                logger.info(f"Executing MCP tool with payload: {payload}")

                result = await control.execute(
                    device_id=command.device_id, commands=payload
                )
                logger.debug(f"MCP tool execution result: {result}")

                success = bool(result and result.get("success"))
                logger.info(f"MCP tool execution success: {success}")

            except Exception as e:
                logger.error(f"Error executing MCP tool: {e}")
                success = False

            if success:
                logger.info("Command executed successfully via MCP tool")
                return {
                    "type": "command_executed",
                    "success": True,
                    "command": command,
                    "message": "Command executed successfully via MCP tool",
                }
            else:
                logger.warning("MCP tool execution failed")
                return {
                    "type": "command_failed",
                    "success": False,
                    "command": command,
                    "message": "MCP tool execution failed",
                }

        # No direct command, get AI analysis
        logger.info("No device command returned, getting AI analysis")
        intent = await llm_use_case.natural_language_processor.understand_intent(query)
        logger.debug(f"Intent analysis: {intent}")

        complex_command = (
            await llm_use_case.natural_language_processor.parse_complex_command(query)
        )
        logger.debug(f"Complex command analysis: {complex_command}")

        logger.info("Returning conversational response")
        return {
            "type": "conversational_response",
            "intent": intent,
            "complex_command": complex_command,
            "context": device_context,
            "suggestions": await llm_use_case.natural_language_processor.generate_command_suggestions(
                query
            ),
        }

    except Exception as e:
        logger.error(f"Error in Ollama + MCP processing: {e}")
        return {
            "type": "error",
            "error": str(e),
            "message": "Failed to process query with Ollama + MCP",
        }


async def _ensure_mcp_server_running(config: Dict[str, Any]) -> None:
    """Ensure MCP server is running; start it in a background subprocess if not."""
    import asyncio
    import sys

    # Config
    server_config = config.get("mcp", {})
    host = server_config.get("host", "127.0.0.1")
    port = int(server_config.get("port", 8000))

    logger.info(f"Checking MCP server status on {host}:{port}")

    # Try to connect to existing server
    try:
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port), timeout=1.0
        )
        writer.close()
        await writer.wait_closed()
        logger.info("MCP server is already running and accessible")
        return
    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        logger.info("MCP server is not running or not accessible")

    # Start server in background
    logger.info("Starting MCP server in background subprocess")
    try:
        import subprocess

        # Start the MCP server
        cmd = [sys.executable, "-m", "owlnest.mcp.server"]
        logger.debug(f"Starting MCP server with command: {' '.join(cmd)}")

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        # Wait a bit for server to start
        await asyncio.sleep(2)

        # Verify server is now accessible
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port), timeout=5.0
            )
            writer.close()
            await writer.wait_closed()
            logger.info("MCP server started successfully and is now accessible")
        except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
            logger.error("MCP server failed to start or is not accessible")
            if process.poll() is None:
                process.terminate()
                logger.warning("Terminated failed MCP server process")

    except Exception as e:
        logger.error(f"Failed to start MCP server: {e}")
        raise


async def _gather_device_context(device_management) -> Dict[str, Any]:
    """Gather current device context for better AI understanding."""
    logger.info("Starting device context gathering")

    try:
        # Get all devices and their current states
        logger.info("Listing all devices")
        devices = await device_management.list_all_devices()
        logger.info(f"Found {len(devices)} devices")

        device_states = {}

        for device in devices:
            try:
                logger.debug(f"Getting status for device: {device.device_id}")
                state = await device_management.get_device_status(device.device_id)
                device_states[device.device_id] = {
                    "name": device.name,
                    "type": device.device_type,
                    "online": state.get("online", False),
                    "status": state.get("status", "unknown"),
                    "properties": state.get("properties", {}),
                }
                logger.debug(
                    f"Device {device.device_id} status: {device_states[device.device_id]}"
                )
            except Exception as e:
                logger.warning(
                    f"Failed to get status for device {device.device_id}: {e}"
                )
                continue

        context = {
            "device_count": len(devices),
            "devices": device_states,
            "timestamp": datetime.now().isoformat(),
        }

        logger.info(
            f"Device context gathered successfully: {len(devices)} devices, {len(device_states)} with status"
        )
        logger.debug(f"Device context: {context}")
        return context

    except Exception as e:
        logger.error(f"Error gathering device context: {e}")
        return {}


def _show_result(result: Dict[str, Any], verbose: bool):
    """Show the result of the processing."""
    if result["type"] == "command_executed":
        _show_success_panel("AI Command Execution", result)
    elif result["type"] == "command_failed":
        console.print(
            Panel(
                f"[bold red]Command Failed[/bold red]\n\n"
                f"[cyan]Command:[/cyan] {result['command']}\n\n"
                f"[yellow]Reason:[/yellow] {result['message']}",
                title="AI Command Execution",
            )
        )
    elif result["type"] == "conversational_response":
        _show_conversational_analysis(result, verbose)
    else:
        console.print(
            Panel(
                f"[bold red]Error[/bold red]\n\n"
                f"[cyan]Error:[/cyan] {result.get('error', 'Unknown error')}\n\n"
                f"[yellow]Message:[/yellow] {result.get('message', 'No message')}",
                title="AI Processing Error",
            )
        )


def _show_success_panel(title: str, result: Dict[str, Any]):
    """Show a success panel for tool execution."""
    console.print(
        Panel(
            f"[bold green]Success![/bold green]\n\n"
            f"[cyan]Result:[/cyan] {result.get('message', 'Operation completed successfully')}\n\n"
            f"[yellow]Details:[/yellow] {result}",
            title=title,
        )
    )


def _show_conversational_analysis(result: Dict[str, Any], verbose: bool):
    """Show conversational AI analysis results."""
    intent = result.get("intent", {})
    complex_command = result.get("complex_command", {})

    if verbose:
        console.print(
            Panel(
                f"[bold blue]Conversational AI Analysis[/bold blue]\n\n"
                f"[cyan]Intent:[/cyan] {intent.get('intent', 'unknown')}\n"
                f"[cyan]Confidence:[/cyan] {intent.get('confidence', 0)}\n"
                f"[cyan]Complex Command Type:[/cyan] {complex_command.get('command_type', 'none')}\n\n"
                f"[yellow]Full Intent Analysis:[/yellow]\n{intent}\n\n"
                f"[yellow]Complex Command Analysis:[/yellow]\n{complex_command}",
                title="AI Analysis Results",
            )
        )
    else:
        console.print(
            Panel(
                f"[bold blue]AI Assistant Response[/bold blue]\n\n"
                f"[cyan]Intent:[/cyan] {intent.get('intent', 'unknown')}\n"
                f"[cyan]Command Type:[/cyan] {complex_command.get('command_type', 'none')}\n\n"
                f"[yellow]Message:[/yellow] {intent.get('suggestions', ['No specific action needed'])[0] if intent.get('suggestions') else 'Query processed by AI assistant'}",
                title="AI Assistant Chat",
            )
        )


def _show_no_action_result(query: str, verbose: bool):
    """Show result when no action is needed."""
    console.print(
        Panel(
            f"[bold yellow]Query Processed[/bold yellow]\n\n"
            f"[cyan]Query:[/cyan] {query}\n\n"
            f"[yellow]Status:[/yellow] No action required\n\n"
            f"This query was processed by the AI assistant but didn't require any device control actions.",
            title="AI Assistant Chat",
        )
    )


@app.command()
def mcp(
    command: str = typer.Argument(..., help="MCP command: server, client, or tools"),
    host: Optional[str] = typer.Option(
        None, "--host", "-h", help="Host for server/client"
    ),
    port: Optional[int] = typer.Option(
        None, "--port", "-p", help="Port for server/client"
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose logging"
    ),
):
    """MCP (Model Context Protocol) commands accessed through the container."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    asyncio.run(_process_mcp_command(command, host, port, verbose))


async def _process_mcp_command(
    command: str, host: Optional[str], port: Optional[int], verbose: bool
):
    """Process MCP commands through the container."""
    try:
        # Import container here to avoid circular imports
        from .infrastructure.container import create_container

        # Create container with default config
        config = {"mcp": {"host": host or "localhost", "port": port or 8000}}
        container = create_container(config)

        if command == "server":
            await _start_mcp_server(container, host, port, verbose)
        elif command == "client":
            await _start_mcp_client(container, host, port)
        elif command == "tools":
            await _list_mcp_tools(container)
        else:
            console.print(f"[red]Unknown MCP command: {command}[/red]")
            console.print("Available commands: server, client, tools")

    except Exception as e:
        console.print(f"[red]Error executing MCP command: {e}[/red]")
        if verbose:
            logger.exception("MCP command error")


async def _start_mcp_server(
    container, host: Optional[str], port: Optional[int], verbose: bool
):
    """Start MCP server through direct import."""
    try:
        # Import MCP server directly since container cannot provide it
        from .mcp.server import OwlnestMCPServer

        mcp_config = container.config.get("mcp", {})
        server_host = host or mcp_config.get("host", "localhost")
        server_port = port or mcp_config.get("port", 8000)

        mcp_server = OwlnestMCPServer(host=server_host, port=server_port)

        console.print(
            Panel.fit(
                f"[bold blue]Starting Owlnest MCP Server[/bold blue]\n"
                f"Host: {server_host}\n"
                f"Port: {server_port}",
                title="Server Configuration",
            )
        )

        await mcp_server.start()

    except Exception as e:
        console.print(f"[red]Failed to start MCP server: {e}[/red]")
        if verbose:
            logger.exception("MCP server error")


async def _start_mcp_client(container, host: Optional[str], port: Optional[int]):
    """Start MCP client through direct import."""
    try:
        # Import MCP client directly since container cannot provide it
        from .mcp.client import OwlnestMCPClient

        client_host = host or "localhost"
        client_port = port or 8000

        mcp_client = OwlnestMCPClient()

        console.print(
            Panel.fit(
                f"[bold blue]Connecting to MCP Server[/bold blue]\n"
                f"Host: {client_host}\n"
                f"Port: {client_port}",
                title="Client Configuration",
            )
        )

        # Connect to server
        await mcp_client.connect(client_host, client_port)
        console.print("[green]Connected to MCP server successfully![/green]")

    except Exception as e:
        console.print(f"[red]Failed to connect to MCP server: {e}[/red]")


async def _list_mcp_tools(container):
    """List available MCP tools through container."""
    try:
        # Get MCP tool provider from container
        tool_provider = container.get_mcp_tool_provider()

        console.print(
            Panel.fit(
                "[bold blue]Available MCP Tools[/bold blue]",
                title="MCP Tools",
            )
        )

        # List available tools
        tools = await tool_provider.get_available_tools()
        for tool in tools:
            console.print(f"• {tool.name}: {tool.description}")

    except Exception as e:
        console.print(f"[red]Failed to list MCP tools: {e}[/red]")


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()

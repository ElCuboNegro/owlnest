Architecture
===========

Overview
--------

Owlnest follows a **Hexagonal Architecture** (Ports and Adapters pattern) to ensure clean separation of concerns, maintainability, and testability. The system is organized into distinct layers with clear boundaries and dependencies.

For detailed information about the hexagonal architecture implementation, see :doc:`hexagonal_architecture`.

Core Components
--------------

MCP Server
~~~~~~~~~~

The **OwlnestMCPServer** provides the Model Context Protocol server implementation:

- Handles client connections and message processing
- Executes MCP tools through the application layer
- Manages client lifecycle and authentication
- Provides tool discovery and execution capabilities

**Key Features:**
- Async/await support for high performance
- JSON-RPC 2.0 protocol compliance
- Tool execution through use cases
- Error handling and logging
- Clean separation from MCP client implementation

MCP Client
~~~~~~~~~~

The **OwlnestMCPClient** enables connections to external MCP servers:

- Connects to remote MCP servers
- Executes tools on remote servers
- Manages connection lifecycle
- Provides tool chain execution

**Key Features:**
- Async connection management
- Tool execution with result handling
- Connection pooling and retry logic
- Server information discovery
- Context manager for connection lifecycle

Tool System
~~~~~~~~~~~

The MCP tool system provides device control capabilities:

- **ListDevicesTool**: Discover and list available devices
- **ControlDeviceTool**: Execute device control commands
- **GetDeviceStatusTool**: Retrieve device status information
- **DiscoverDevicesTool**: Find new devices on the network

**Tool Execution Flow:**
1. MCP client sends tool call request
2. Server routes to appropriate use case
3. Use case orchestrates domain operations
4. Infrastructure adapters execute external calls
5. Results are returned through the MCP protocol

Architecture Layers
------------------

Domain Layer
~~~~~~~~~~~~

The core business logic containing:

- **Entities**: TuyaDevice, DeviceCommand, DeviceState, AutomationRule
- **Ports**: Abstract interfaces for external dependencies
- **Value Objects**: DeviceType, DeviceStatus, etc.

**Key Principles:**
- Pure business logic with no external dependencies
- Clear entity relationships and business rules
- Immutable value objects for data integrity

Application Layer
~~~~~~~~~~~~~~~~

Business use cases that orchestrate operations:

- **DeviceManagementUseCase**: Device operations and discovery
- **HomeAutomationUseCase**: Automation rule management
- **MCPIntegrationUseCase**: MCP tool coordination
- **ConfigurationUseCase**: Configuration management
- **LLMIntegrationUseCase**: AI-powered features and natural language processing

**Key Principles:**
- Orchestrates domain operations through ports
- Handles business logic and error management
- Coordinates between different services
- No direct infrastructure dependencies

Infrastructure Layer
~~~~~~~~~~~~~~~~~~~

Concrete implementations of domain ports:

- **TuyaDeviceControlService**: Tuya IoT Platform integration
- **FileBasedDeviceRepository**: Device data persistence
- **ConsoleNotificationService**: User notifications
- **FileBasedLoggingService**: Operation logging
- **LLM Adapters**: Ollama and mock LLM service implementations

**Key Principles:**
- Implements domain ports with concrete technologies
- Handles external system integrations
- Provides dependency injection container
- Manages configuration and environment setup

MCP Integration Layer
~~~~~~~~~~~~~~~~~~~~~

Model Context Protocol implementation:

- **Server**: MCP server with tool execution
- **Client**: MCP client for external connections
- **Tools**: MCP tool implementations
- **Models**: Protocol data structures
- **Configuration**: MCP-specific configuration management

**Key Principles:**
- Clean separation from core business logic
- Protocol-compliant implementation
- Extensible tool system
- Proper error handling and validation

CLI Layer
~~~~~~~~~

User interface components:

- **Main CLI**: Primary command-line interface with Typer
- **MCP CLI**: MCP-specific commands and configuration
- **Rich Console**: Beautiful terminal output with Rich library

**Key Principles:**
- User-friendly command structure
- Consistent error handling
- Interactive configuration setup
- Clear help and documentation

Configuration Management
-----------------------

The system uses a centralized configuration approach:

- **Automatic Creation**: Configuration files are created on first run
- **Interactive Setup**: Prompts for required credentials
- **Environment Support**: Configuration in user's home directory
- **Validation**: Ensures required fields are present

**Configuration Structure:**
- MCP server settings (host, port)
- Tuya IoT Platform credentials
- Ollama integration settings
- Logging and data file paths

**Configuration Features:**
- JSON-based configuration storage
- Automatic fallback to defaults
- Configuration validation and completeness checking
- Secure credential storage

Code Quality & Standards
------------------------

**Code Formatting:**
- Black code formatter for consistent Python style
- isort for organized import statements
- Flake8 for linting and code quality enforcement

**Architectural Validation:**
- Importlinter for dependency rule enforcement
- Clear layer boundaries and dependency flow
- No circular dependencies
- Proper separation of concerns

**Type Safety:**
- Comprehensive type hints throughout the codebase
- Pydantic models for data validation
- Optional and Union types for flexible APIs

Security Considerations
----------------------

- **Credential Storage**: Sensitive data stored in user's home directory
- **Access Control**: MCP server can be configured with authentication
- **Network Security**: MCP connections can use TLS encryption
- **Input Validation**: All external inputs are validated and sanitized
- **Error Handling**: Secure error messages without information leakage

Current Implementation Status
----------------------------

**Completed Features:**
- Core hexagonal architecture implementation
- MCP server and client with full protocol support
- Comprehensive tool system for device management
- Configuration management with interactive setup
- CLI interface with rich terminal output
- LLM integration framework (Ollama + Mock adapters)

**In Progress:**
- Tuya IoT Platform integration (framework ready)
- Device discovery and control implementation
- Automation rule engine development

**Planned Features:**
- Plugin system for extensible tools
- Multi-platform device support
- Advanced automation and scheduling
- Cloud integration and synchronization
- Web-based control interface

Future Enhancements
-------------------

- **Plugin System**: Extensible tool and adapter architecture
- **Multi-Platform Support**: Additional smart home platforms
- **Advanced Automation**: Complex rule engine and scheduling
- **Cloud Integration**: Remote access and synchronization
- **Mobile Interface**: Web-based control panel
- **AI-Powered Features**: Natural language device control
- **Advanced Analytics**: Device usage patterns and optimization

Testing Strategy
----------------

- **Unit Tests**: Individual component testing with pytest
- **Integration Tests**: Layer interaction testing
- **Architecture Tests**: Importlinter validation
- **End-to-End Tests**: Full system workflow testing
- **Code Quality Tests**: Flake8, Black, and isort validation

**Testing Principles:**
- Mock external dependencies for isolated testing
- Comprehensive error scenario coverage
- Performance testing for async operations
- User experience testing for CLI interfaces

The hexagonal architecture ensures that each layer can be tested independently with mocked dependencies, making the system highly testable and maintainable. The current implementation provides a solid foundation for future enhancements while maintaining clean architectural boundaries.

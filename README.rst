.. image:: https://github.com/elcubonegro/owlnest/workflows/CI/badge.svg
    :alt: CI Status
    :target: https://github.com/elcubonegro/owlnest/actions/workflows/ci.yml
.. image:: https://img.shields.io/pypi/v/owlnest.svg
    :alt: PyPI Version
    :target: https://pypi.org/project/owlnest/
.. image:: https://img.shields.io/pypi/pyversions/owlnest.svg
    :alt: Python Versions
    :target: https://pypi.org/project/owlnest/
.. image:: https://img.shields.io/badge/license-MIT-blue.svg
    :alt: License
    :target: https://github.com/elcubonegro/owlnest/blob/main/LICENSE.txt

.. image:: https://img.shields.io/badge/-PyScaffold-005CA0?logo=pyscaffold
    :alt: Project generated with PyScaffold
    :target: https://pyscaffold.org/

|

=======
owlnest
=======

A comprehensive home automation solution that integrates Tuya devices with the Model Context Protocol (MCP) for AI assistant integration.

Features
--------

- **Tuya Device Management**: Control and monitor Tuya smart home devices
- **MCP Integration**: Full Model Context Protocol support for AI assistants
- **Rich CLI**: Beautiful terminal interface with comprehensive commands
- **Tool System**: Extensible tool-based architecture for automation
- **Async Operations**: Non-blocking device control and monitoring

Installation
------------

.. code-block:: bash

    # Basic installation
    pip install owlnest

    # With documentation support
    pip install owlnest[docs]

    # With testing support
    pip install owlnest[testing]

    # With both
    pip install owlnest[testing,docs]

Quick Start
-----------

1. **Start the MCP Server**:

   .. code-block:: bash

       owlnest mcp server

2. **List Available Tools**:

   .. code-block:: bash

       owlnest mcp tools

3. **Test MCP Connection**:

   .. code-block:: bash

       owlnest mcp test

4. **Interactive Client Mode**:

   .. code-block:: bash

       owlnest mcp client

MCP Tools
---------

The following MCP tools are available for AI assistants:

- **list_devices**: List all available Tuya devices
- **control_device**: Control a specific device with commands
- **get_device_status**: Get current status of a device
- **discover_devices**: Discover new devices on the network

CLI Commands
------------

**Main Commands:**

.. code-block:: bash

    owlnest --help              # Show help
    owlnest version             # Show version
    owlnest info                # Show project information

**MCP Commands:**

.. code-block:: bash

    owlnest mcp server          # Start MCP server
    owlnest mcp client          # Connect to MCP server
    owlnest mcp tools           # List available tools
    owlnest mcp test            # Test MCP connection
    owlnest mcp config          # Manage configuration
    owlnest mcp where           # Show config file location

**Server Options:**

.. code-block:: bash

    owlnest mcp server --host 0.0.0.0 --port 9000 --verbose

**Client Options:**

.. code-block:: bash

    owlnest mcp client --host localhost --port 8000 info

Configuration
-------------

Configuration is stored in ``~/.owlnest/mcp_config.json``:

.. code-block:: json

    {
      "host": "localhost",
      "port": 8000
    }

Set configuration via CLI:

.. code-block:: bash

    owlnest mcp config --set-host 0.0.0.0
    owlnest mcp config --set-port 9000
    owlnest mcp config --show

AI Assistant Integration
-----------------------

Connect your AI assistant to Owlnest:

1. Start the MCP server: ``owlnest mcp server``
2. Configure your AI assistant to connect to the MCP server
3. Use natural language to control your Tuya devices

Example AI interactions:

- "Turn on the living room light"
- "What's the status of my kitchen switch?"
- "List all my smart devices"
- "Discover new devices on my network"

Development
-----------

**Setup Development Environment:**

.. code-block:: bash

    git clone <repository>
    cd owlnest
    pip install -e ".[testing,docs]"
    pre-commit install

**Run Tests:**

.. code-block:: bash

    pytest

**Code Quality:**

.. code-block:: bash

    black src/ tests/
    isort src/ tests/
    flake8 src/ tests/
    mypy src/

**Run CI Locally:**

.. code-block:: bash

    # Run all tests with tox
    tox

    # Run linting only
    tox -e lint

    # Run tests only
    tox -e py312

    # Build documentation
    tox -e docs

    # Run doctests
    tox -e doctests

    # Check for broken links
    tox -e linkcheck

    # Run with coverage
    pytest --cov=owlnest --cov-report=html

    # Check CI configuration
    python scripts/check_ci.py

Architecture
-----------

The project follows a modular architecture with clear separation of concerns:

- **MCP Server**: Handles AI assistant requests
- **MCP Client**: Connects to other MCP servers
- **Tools System**: Extensible automation tools
- **CLI Interface**: Rich terminal interface
- **Data Models**: Pydantic-based validation

See :doc:`architecture` for detailed architectural decisions.

Contributing
-----------

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

Please ensure you have pre-commit installed and configured.

License
-------

This project is licensed under the MIT License - see the LICENSE file for details.

.. _pyscaffold-notes:

Making Changes & Contributing
============================

This project uses `pre-commit`_, please make sure to install it before making any
changes::

    pip install pre-commit
    cd owlnest
    pre-commit install

It is a good idea to update the hooks to the latest version::

    pre-commit autoupdate

Don't forget to tell your contributors to also install and use pre-commit.

.. _pre-commit: https://pre-commit.com/

Note
====

This project has been set up using PyScaffold 4.6. For details and usage
information on PyScaffold see https://pyscaffold.org/.

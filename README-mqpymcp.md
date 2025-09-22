# mqpymcp - IBM MQ MCP Server (PyMQI Implementation)

An IBM MQ Model Context Protocol (MCP) server that provides direct access to IBM MQ queue managers using the PyMQI Python library. This implementation offers native MQ connectivity without requiring the MQ Administrative REST API.

## Overview

mqpymcp is a FastMCP-based server that exposes IBM MQ administrative operations as MCP tools, allowing AI agents and LLMs to interact directly with IBM MQ queue managers. Unlike REST API-based implementations, this server uses PyMQI for direct MQ client connections.

## Features

- **Direct MQ Connection**: Uses PyMQI for native IBM MQ client connectivity
- **Administrative Operations**: Support for MQSC commands and queue management
- **Queue Manager Discovery**: List and monitor queue manager status
- **Version Information**: Retrieve IBM MQ installation details
- **Secure Connections**: Support for SSL/TLS and authentication

## Available Tools

### `dspmq()`
Lists available queue managers and their running status.

**Returns**: Queue manager names and their current status (running/stopped)

### `dspmqver()`
Displays IBM MQ version and installation information.

**Returns**: Version details, build information, and installation path

### `runmqsc(qmgr_name: str, mqsc_command: str)`
Executes MQSC commands against a specified queue manager.

**Parameters**:
- `qmgr_name`: Name of the target queue manager
- `mqsc_command`: MQSC command to execute

**Supported Commands**:
- `DISPLAY QUEUE(*)` - List all queues
- `DISPLAY CHANNEL(*)` - List all channels
- `DISPLAY QMGR` - Show queue manager details
- `DISPLAY QSTATUS(*)` - Show queue status information
- `DEFINE QLOCAL(name)` - Create local queues

## Prerequisites

### System Requirements
- Python 3.12 or higher
- IBM MQ Client libraries installed and configured
- Access to IBM MQ queue manager

### IBM MQ Client Installation
The server requires IBM MQ client libraries to be installed on the system:

#### Linux/Unix
```bash
# Download and install IBM MQ Client from IBM website
# Ensure libmqic_r.so is available in library path
export LD_LIBRARY_PATH=/opt/mqm/lib64:$LD_LIBRARY_PATH
```

#### Windows
```cmd
# Install IBM MQ Client
# Ensure mqic.dll is available in system PATH
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd mq-mcp-server
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -e .
   ```

3. **Configure connection parameters** in `mqpymcp.py`:
   ```python
   QUEUE_MANAGER = "QM1"              # Your queue manager name
   CHANNEL = "DEV.ADMIN.SVRCONN"      # Client connection channel
   HOST = "localhost"                  # MQ server hostname
   PORT = "1414"                      # MQ listener port
   USER = "admin"                     # MQ user (if required)
   PASSWORD = "your_password"         # MQ password (if required)
   ```

## Usage

### Running the Server

```bash
# Start the MCP server
mqpymcp
```

The server runs using stdio transport, making it suitable for integration with MCP clients like Claude Code.

### Example Operations

#### List Queue Managers
```python
# Using the dspmq tool
result = await dspmq()
# Returns: name = QM1, running = running
```

#### Display All Queues
```python
# Using the runmqsc tool
result = await runmqsc("QM1", "DISPLAY QUEUE(*)")
# Returns formatted queue information
```

#### Check Queue Status
```python
# Display specific queue status
result = await runmqsc("QM1", "DISPLAY QSTATUS(DEV.QUEUE.1)")
# Returns current depth and status information
```

## Configuration

### Connection Parameters
Edit the connection configuration in `mqpymcp.py`:

```python
# MQ Connection Configuration
QUEUE_MANAGER = "QM1"
CHANNEL = "DEV.ADMIN.SVRCONN"
HOST = "localhost"
PORT = "1414"
USER = "admin"
PASSWORD = "RadhaKrishna135#"
```

### SSL/TLS Configuration
For secure connections, configure the SSL options:

```python
sco = pymqi.SCO()
sco.KeyRepository = "/path/to/key/repository"  # Set for SSL
```

## Integration with Claude Code

Add the server to your Claude Code MCP configuration:

```json
{
  "mcpServers": {
    "mqpymcp": {
      "command": "mqpymcp",
      "transport": "stdio"
    }
  }
}
```

## Architecture

### Components
- **FastMCP Framework**: Provides MCP protocol implementation
- **PyMQI Integration**: Handles IBM MQ client connections
- **Command Processors**: Handle specific MQSC command types
- **Response Formatters**: Convert MQ responses to readable format

### Connection Management
- Establishes connections per command execution
- Automatic connection cleanup and error handling
- Support for both authenticated and anonymous connections

## Error Handling

The server provides comprehensive error handling for:
- MQ connection failures
- Invalid MQSC commands
- Authentication errors
- Network connectivity issues
- Missing MQ client libraries

## Security Considerations

- **Credentials**: Store passwords securely, avoid hardcoding in production
- **Access Control**: Ensure MQ user has appropriate permissions
- **Network**: Use secure channels (SSL/TLS) for production environments
- **Audit**: Monitor MQ operations through MQ audit logs

## Troubleshooting

### Common Issues

#### "libmqic_r.so: cannot open shared object file"
- **Cause**: IBM MQ client libraries not installed or not in library path
- **Solution**: Install MQ client and set `LD_LIBRARY_PATH`

#### "ModuleNotFoundError: No module named 'pymqe'"
- **Cause**: Incomplete PyMQI installation or missing MQ libraries
- **Solution**: Reinstall PyMQI after installing MQ client libraries

#### "All connection attempts failed"
- **Cause**: Queue manager not running or incorrect connection parameters
- **Solution**: Verify queue manager status and connection settings

### Debug Mode
Enable debug logging by setting:
```python
logging.basicConfig(level=logging.DEBUG)
```

## Development

### Project Structure
```
mq-mcp-server/
├── mqpymcp.py          # Main MCP server implementation
├── mqmcpserver.py      # REST API-based server (alternative)
├── pyproject.toml      # Python package configuration
└── README-mqpymcp.md   # This documentation
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make changes and add tests
4. Submit a pull request

## License

Licensed under the Apache License, Version 2.0. See the source code for full license text.

## Support

For issues and questions:
- Check IBM MQ documentation for MQSC commands
- Verify PyMQI installation and MQ client libraries
- Review MQ error logs for connection issues

## Related Projects

- **mqmcpserver.py**: REST API-based MCP server for IBM MQ
- **FastMCP**: Framework for building MCP servers
- **PyMQI**: Python interface to IBM MQ
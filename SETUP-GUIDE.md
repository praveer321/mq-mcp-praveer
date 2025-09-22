# IBM MQ MCP Server Setup Guide

This guide covers the setup and configuration of both IBM MQ MCP server implementations: the REST API-based server (`mqmcpserver`) and the PyMQI-based server (`mqpymcp`).

## Overview

This repository provides two different MCP server implementations for IBM MQ:

1. **mqmcpserver** - Uses IBM MQ Administrative REST API
2. **mqpymcp** - Uses PyMQI for direct MQ client connections

## Prerequisites

### Common Requirements
- Python 3.12 or higher
- IBM MQ installation (Client or Server)
- Network access to IBM MQ queue manager

### For mqmcpserver (REST API)
- IBM MQ Web Server (mqweb) running
- Administrative user with REST API access

### For mqpymcp (PyMQI)
- IBM MQ Client libraries installed
- MQ client channel configured

## Installation

### 1. Clone Repository
```bash
git clone <repository-url>
cd mq-mcp-server
```

### 2. Install Dependencies
```bash
# Install the package in development mode
pip install -e .

# Dependencies will be installed automatically:
# - httpx>=0.28.1 (for REST API calls)
# - mcp[cli]>=1.11.0 (MCP framework)
# - pymqi>=1.12.0 (IBM MQ Python interface)
```

## Setup Guide: mqmcpserver (REST API Version)

### Prerequisites
- IBM MQ Web Server running on port 9443 (default) or custom port
- Valid user credentials with administrative permissions

### 1. Configure IBM MQ Web Server

#### Start mqweb server:
```bash
# On Linux/Unix
strmqweb

# On Windows
strmqweb.bat
```

#### Verify mqweb is running:
```bash
# Check if the web server is listening
netstat -an | grep 9443
```

### 2. Configure Connection Parameters

Edit `mqmcpserver.py` and update the following variables:

```python
# Change this to point to your mqweb server
URL_BASE = "https://localhost:9443/ibmmq/rest/v3/admin/"

# Change these to a suitable user in your mqweb server
USER_NAME = "admin"
PASSWORD = "your_password"
```

#### Common URL patterns:
- **Local installation**: `https://localhost:9443/ibmmq/rest/v3/admin/`
- **Remote server**: `https://your-mq-server:9443/ibmmq/rest/v3/admin/`
- **Custom port**: `https://localhost:10443/ibmmq/rest/v3/admin/`

### 3. Set Up MQ Web Server Authentication

#### Create a user with administrative privileges:
```bash
# Add user to mqwebadmin group (Linux)
sudo usermod -a -G mqwebadmin admin

# On Windows, use IBM MQ Explorer or command line tools
```

#### Configure mqwebuser.xml (if using file-based auth):
```xml
<user name="admin" password="your_password">
    <group name="MQWebAdmin"/>
</user>
```

### 4. Test the REST API Connection

```bash
# Test REST API connectivity
curl -k -u admin:your_password \
  https://localhost:9443/ibmmq/rest/v3/admin/qmgr/
```

### 5. Run the Server

```bash
# Start the mqmcpserver
python mqmcpserver.py
```

## Setup Guide: mqpymcp (PyMQI Version)

### Prerequisites
- IBM MQ Client libraries installed and configured
- MQ client channel available

### 1. Install IBM MQ Client Libraries

#### Linux/Unix:
```bash
# Download IBM MQ Client from IBM website
# Extract to /opt/mqm (or preferred location)

# Set environment variables
export MQ_INSTALLATION_PATH=/opt/mqm
export LD_LIBRARY_PATH=$MQ_INSTALLATION_PATH/lib64:$LD_LIBRARY_PATH
export PATH=$MQ_INSTALLATION_PATH/bin:$PATH

# Add to ~/.bashrc for persistence
echo 'export MQ_INSTALLATION_PATH=/opt/mqm' >> ~/.bashrc
echo 'export LD_LIBRARY_PATH=$MQ_INSTALLATION_PATH/lib64:$LD_LIBRARY_PATH' >> ~/.bashrc
echo 'export PATH=$MQ_INSTALLATION_PATH/bin:$PATH' >> ~/.bashrc
```

#### Windows:
```cmd
# Install IBM MQ Client using installer
# Ensure installation directory is in PATH
set PATH=C:\\Program Files\\IBM\\MQ\\bin;%PATH%
```

### 2. Configure Connection Parameters

Edit `mqpymcp.py` and update the connection settings:

```python
# MQ Connection Configuration
QUEUE_MANAGER = "QM1"                    # Your queue manager name
CHANNEL = "DEV.ADMIN.SVRCONN"           # Client connection channel
HOST = "localhost"                       # MQ server hostname
PORT = "1414"                           # MQ listener port
USER = "admin"                          # MQ user (if authentication required)
PASSWORD = "your_password"              # MQ password (if authentication required)
```

### 3. Configure MQ Channel (on MQ Server)

Create a server connection channel if it doesn't exist:

```mqsc
# Connect to queue manager
runmqsc QM1

# Define server connection channel
DEFINE CHANNEL(DEV.ADMIN.SVRCONN) CHLTYPE(SVRCONN) TRPTYPE(TCP) MCAUSER('admin')

# Set channel authentication (allow admin user)
SET CHLAUTH(DEV.ADMIN.SVRCONN) TYPE(USERMAP) CLNTUSER('admin') USERSRC(MAP) MCAUSER('admin') ACTION(ADD)

# Start channel
START CHANNEL(DEV.ADMIN.SVRCONN)

# End MQSC session
END
```

### 4. Test PyMQI Connection

```python
# Test script to verify PyMQI connectivity
import pymqi

qmgr_name = 'QM1'
channel = 'DEV.ADMIN.SVRCONN'
host = 'localhost'
port = '1414'

conn_info = f"{host}({port})"
cd = pymqi.CD()
cd.ChannelName = channel
cd.ConnectionName = conn_info
cd.ChannelType = pymqi.CMQC.MQCHT_CLNTCONN
cd.TransportType = pymqi.CMQC.MQXPT_TCP

try:
    qmgr = pymqi.connect(qmgr_name, cd)
    print("Connection successful!")
    qmgr.disconnect()
except Exception as e:
    print(f"Connection failed: {e}")
```

### 5. Run the Server

```bash
# Start the mqpymcp server
mqpymcp
```

## Integration with Claude Code

### Add to MCP Configuration

Add either server to your Claude Code MCP configuration:

```json
{
  "mcpServers": {
    "mqmcpserver": {
      "command": "python",
      "args": ["/path/to/mq-mcp-server/mqmcpserver.py"],
      "transport": "stdio"
    },
    "mqpymcp": {
      "command": "mqpymcp",
      "transport": "stdio"
    }
  }
}
```

### Verify Integration

Use Claude Code to test the integration:
```
/mcp
```

You should see the MQ tools listed:
- `mcp__mqmcp__dspmq`
- `mcp__mqmcp__dspmqver`
- `mcp__mqmcp__runmqsc`

## Troubleshooting

### Common Issues for mqmcpserver

#### "Connection refused" error:
- **Check**: mqweb server is running
- **Solution**: Start mqweb with `strmqweb`

#### "SSL certificate verification failed":
- **Cause**: Self-signed certificates
- **Solution**: Use `verify=False` in client (already configured)

#### "401 Unauthorized":
- **Cause**: Incorrect credentials or insufficient permissions
- **Solution**: Verify user exists and has MQWebAdmin role

### Common Issues for mqpymcp

#### "libmqic_r.so: cannot open shared object file":
- **Cause**: MQ client libraries not installed or not in library path
- **Solution**: Install MQ client and set `LD_LIBRARY_PATH`

#### "MQRC_NOT_AUTHORIZED (2035)":
- **Cause**: User not authorized to connect
- **Solution**: Configure channel authentication rules

#### "MQRC_CHANNEL_NOT_AVAILABLE (2537)":
- **Cause**: Channel not defined or not started
- **Solution**: Define and start the server connection channel

#### "MQRC_HOST_NOT_AVAILABLE (2538)":
- **Cause**: Cannot connect to host/port
- **Solution**: Verify hostname, port, and network connectivity

## Performance Considerations

### mqmcpserver (REST API)
- **Pros**: No client library dependencies, works through firewalls
- **Cons**: Requires mqweb server, HTTP overhead
- **Best for**: Remote administration, web-based deployments

### mqpymcp (PyMQI)
- **Pros**: Direct connection, better performance, full MQ API access
- **Cons**: Requires client libraries, more complex setup
- **Best for**: Local administration, high-volume operations

## Security Best Practices

### For Both Implementations
1. **Use strong passwords** and rotate them regularly
2. **Enable SSL/TLS** for production environments
3. **Limit user permissions** to minimum required
4. **Monitor access logs** for suspicious activity
5. **Use environment variables** for sensitive configuration

### REST API Specific
```python
# Use environment variables for credentials
import os
USER_NAME = os.getenv('MQ_USERNAME', 'admin')
PASSWORD = os.getenv('MQ_PASSWORD')
```

### PyMQI Specific
```python
# Configure SSL for secure connections
sco = pymqi.SCO()
sco.KeyRepository = '/path/to/ssl/keystore'
sco.CertificateLabel = 'your_cert_label'
```

## Support and Resources

- **IBM MQ Documentation**: https://www.ibm.com/docs/en/ibm-mq
- **PyMQI Documentation**: https://github.com/dsuch/pymqi
- **MCP Protocol**: https://modelcontextprotocol.io/
- **FastMCP Framework**: https://github.com/jlowin/fastmcp

## Next Steps

1. Choose the implementation that best fits your environment
2. Complete the setup for your chosen implementation
3. Test the connection and available tools
4. Integrate with your preferred MCP client
5. Explore advanced MQ operations and automation
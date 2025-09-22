#
# Copyright (c) 2025 IBM Corp.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import logging
import json
import pymqi
import subprocess
import os
from typing import Any
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("mqpymcp")

# MQ Connection Configuration
# Change these values to match your environment
QUEUE_MANAGER = "QM1"
CHANNEL = "DEV.ADMIN.SVRCONN"
HOST = "localhost"
PORT = "10414"
USER = "admin"
PASSWORD = "RadhaKrishna135#"

# Connection parameters
conn_info = f"{HOST}({PORT})"
cd = pymqi.CD()
cd.ChannelName = CHANNEL
cd.ConnectionName = conn_info
cd.ChannelType = pymqi.CMQC.MQCHT_CLNTCONN
cd.TransportType = pymqi.CMQC.MQXPT_TCP

# Security options
sco = pymqi.SCO()
sco.KeyRepository = None  # Set if using SSL

@mcp.tool()
async def dspmq() -> str:
    """List available queue managers and whether they are running or not
    """
    try:
        # Use dmpmqinf command to get queue manager information
        result = subprocess.run(['dspmq'], capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return prettify_dspmq_pymqi(result.stdout)
        else:
            return f"Error running dspmq: {result.stderr}"
    except subprocess.TimeoutExpired:
        return "Error: dspmq command timed out"
    except FileNotFoundError:
        return "Error: dspmq command not found. Ensure IBM MQ client is installed and in PATH"
    except Exception as err:
        return f"Error: {str(err)}"

def prettify_dspmq_pymqi(output: str) -> str:
    """Format dspmq command output"""
    prettifiedOutput = "\n---\n"
    lines = output.strip().split('\n')

    for line in lines:
        if line.strip():
            # Parse dspmq output format: QMNAME(qmname) STATUS(status)
            if 'QMNAME(' in line and 'STATUS(' in line:
                # Extract queue manager name and status
                qm_start = line.find('QMNAME(') + 7
                qm_end = line.find(')', qm_start)
                qm_name = line[qm_start:qm_end] if qm_end > qm_start else "Unknown"

                status_start = line.find('STATUS(') + 7
                status_end = line.find(')', status_start)
                status = line[status_start:status_end] if status_end > status_start else "Unknown"

                prettifiedOutput += f"name = {qm_name}, running = {status.lower()}\n---\n"
            else:
                prettifiedOutput += f"{line}\n---\n"

    return prettifiedOutput

@mcp.tool()
async def dspmqver() -> str:
    """Display the version of IBM MQ for the current installation
    """
    try:
        # Use dspmqver command to get MQ version information
        result = subprocess.run(['dspmqver'], capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return prettify_dspmqver_pymqi(result.stdout)
        else:
            return f"Error running dspmqver: {result.stderr}"
    except subprocess.TimeoutExpired:
        return "Error: dspmqver command timed out"
    except FileNotFoundError:
        return "Error: dspmqver command not found. Ensure IBM MQ client is installed and in PATH"
    except Exception as err:
        return f"Error: {str(err)}"

def prettify_dspmqver_pymqi(output: str) -> str:
    """Format dspmqver command output"""
    prettifiedOutput = "\n---\n"
    lines = output.strip().split('\n')

    version_info = {}
    for line in lines:
        if ':' in line:
            key, value = line.split(':', 1)
            version_info[key.strip()] = value.strip()

    # Extract key version information
    if 'Name' in version_info:
        prettifiedOutput += f"Installation Name: {version_info['Name']}\n"
    if 'Version' in version_info:
        prettifiedOutput += f"Version: {version_info['Version']}\n"
    if 'Level' in version_info:
        prettifiedOutput += f"Level: {version_info['Level']}\n"
    if 'BuildType' in version_info:
        prettifiedOutput += f"Build Type: {version_info['BuildType']}\n"
    if 'Platform' in version_info:
        prettifiedOutput += f"Platform: {version_info['Platform']}\n"
    if 'InstPath' in version_info:
        prettifiedOutput += f"Installation Path: {version_info['InstPath']}\n"

    # If no structured data found, return raw output
    if not version_info:
        prettifiedOutput += output

    prettifiedOutput += "\n---\n"
    return prettifiedOutput

@mcp.tool()
async def runmqsc(qmgr_name: str, mqsc_command: str) -> str:
    """Run an MQSC command against a specific queue manager

    Args:
        qmgr_name: A queue manager name
        mqsc_command: An MQSC command to run on the queue manager
    """
    qmgr = None
    try:
        # Connect to queue manager using pymqi
        qmgr = pymqi.connect(qmgr_name, cd, sco)

        # Create PCF (Programmable Command Format) object
        pcf = pymqi.PCFExecute(qmgr)

        # For MQSC commands, we need to use the runmqsc approach
        # This is a simplified implementation - in practice, you'd parse
        # the MQSC command and convert it to appropriate PCF calls

        if mqsc_command.upper().startswith('DISPLAY QUEUE'):
            return handle_display_queue(pcf, mqsc_command)
        elif mqsc_command.upper().startswith('DISPLAY CHANNEL'):
            return handle_display_channel(pcf, mqsc_command)
        elif mqsc_command.upper().startswith('DISPLAY QMGR'):
            return handle_display_qmgr(pcf, mqsc_command)
        elif mqsc_command.upper().startswith('DISPLAY QSTATUS'):
            return handle_display_qstatus(pcf, mqsc_command)
        elif mqsc_command.upper().startswith('DEFINE QLOCAL'):
            return handle_define_qlocal(pcf, qmgr, mqsc_command)
        else:
            # For other commands, fall back to system runmqsc
            return run_system_mqsc(qmgr_name, mqsc_command)

    except pymqi.MQMIError as e:
        return f"MQMI Error: {e}"
    except Exception as err:
        return f"Error: {str(err)}"
    finally:
        if qmgr:
            try:
                qmgr.disconnect()
            except:
                pass

def handle_display_queue(pcf, command):
    """Handle DISPLAY QUEUE commands"""
    try:
        # Parse queue name from command
        queue_name = "*"
        if "(" in command and ")" in command:
            start = command.find("(") + 1
            end = command.find(")", start)
            queue_name = command[start:end]

        # Get queue information using PCF
        args = {pymqi.CMQC.MQCA_Q_NAME: queue_name}

        # Check if specific attributes are requested
        if "MAXDEPTH" in command.upper():
            args[pymqi.CMQC.MQIA_MAX_Q_DEPTH] = None
        if "CHLTYPE" in command.upper():
            args[pymqi.CMQC.MQIA_Q_TYPE] = None

        response = pcf.MQCMD_INQUIRE_Q(args)
        return prettify_pcf_response(response, "queue")

    except Exception as e:
        return f"Error handling DISPLAY QUEUE: {str(e)}"

def handle_display_channel(pcf, command):
    """Handle DISPLAY CHANNEL commands"""
    try:
        # Parse channel name and type from command
        channel_name = "*"
        if "(" in command and ")" in command:
            start = command.find("(") + 1
            end = command.find(")", start)
            channel_name = command[start:end]

        args = {pymqi.CMQC.MQCA_CHANNEL_NAME: channel_name}

        # Check for channel type filter
        if "CHLTYPE(SVRCONN)" in command.upper():
            args[pymqi.CMQC.MQIA_CHANNEL_TYPE] = pymqi.CMQC.MQCHT_SVRCONN

        response = pcf.MQCMD_INQUIRE_CHANNEL(args)
        return prettify_pcf_response(response, "channel")

    except Exception as e:
        return f"Error handling DISPLAY CHANNEL: {str(e)}"

def handle_display_qmgr(pcf, command):
    """Handle DISPLAY QMGR commands"""
    try:
        args = {}
        response = pcf.MQCMD_INQUIRE_Q_MGR(args)
        return prettify_pcf_response(response, "qmgr")

    except Exception as e:
        return f"Error handling DISPLAY QMGR: {str(e)}"

def handle_display_qstatus(pcf, command):
    """Handle DISPLAY QSTATUS commands"""
    try:
        # Parse queue name from command
        queue_name = "*"
        if "(" in command and ")" in command:
            start = command.find("(") + 1
            end = command.find(")", start)
            queue_name = command[start:end]

        args = {pymqi.CMQC.MQCA_Q_NAME: queue_name}
        response = pcf.MQCMD_INQUIRE_Q_STATUS(args)
        return prettify_pcf_response(response, "qstatus")

    except Exception as e:
        return f"Error handling DISPLAY QSTATUS: {str(e)}"

def handle_define_qlocal(pcf, qmgr, command):
    """Handle DEFINE QLOCAL commands"""
    try:
        # Parse queue name from command
        if "(" in command and ")" in command:
            start = command.find("(") + 1
            end = command.find(")", start)
            queue_name = command[start:end]
        else:
            return "Error: Invalid DEFINE QLOCAL syntax"

        # Create the queue
        args = {
            pymqi.CMQC.MQCA_Q_NAME: queue_name,
            pymqi.CMQC.MQIA_Q_TYPE: pymqi.CMQC.MQQT_LOCAL
        }

        response = pcf.MQCMD_CREATE_Q(args)
        return f"\n---\nAMQ8006I: IBM MQ queue created.\n---\n"

    except Exception as e:
        return f"Error handling DEFINE QLOCAL: {str(e)}"

def run_system_mqsc(qmgr_name, command):
    """Fallback to system runmqsc command"""
    try:
        process = subprocess.Popen(
            ['runmqsc', qmgr_name],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30
        )

        stdout, stderr = process.communicate(input=command + '\nend\n')

        if process.returncode == 0:
            return prettify_runmqsc_pymqi(stdout)
        else:
            return f"Error: {stderr}"

    except Exception as e:
        return f"Error running system runmqsc: {str(e)}"

def prettify_runmqsc_pymqi(output: str) -> str:
    """Format runmqsc command output"""
    prettifiedOutput = "\n---\n"
    lines = output.strip().split('\n')

    for line in lines:
        line = line.strip()
        if line and not line.startswith('Starting MQSC') and not line.startswith('1 :') and line != 'end':
            prettifiedOutput += line + "\n---\n"

    return prettifiedOutput

def prettify_pcf_response(response, command_type):
    """Format PCF response data"""
    prettifiedOutput = "\n---\n"

    if isinstance(response, list):
        for item in response:
            if command_type == "queue":
                prettify_queue_info(item, prettifiedOutput)
            elif command_type == "channel":
                prettify_channel_info(item, prettifiedOutput)
            elif command_type == "qmgr":
                prettify_qmgr_info(item, prettifiedOutput)
            elif command_type == "qstatus":
                prettify_qstatus_info(item, prettifiedOutput)
            prettifiedOutput += "---\n"
    else:
        prettifiedOutput += str(response) + "\n---\n"

    return prettifiedOutput

def prettify_queue_info(queue_info, output):
    """Format queue information"""
    if pymqi.CMQC.MQCA_Q_NAME in queue_info:
        queue_name = queue_info[pymqi.CMQC.MQCA_Q_NAME].strip()
        output += f"AMQ8409I: Display Queue details.   QUEUE({queue_name})"

        if pymqi.CMQC.MQIA_Q_TYPE in queue_info:
            q_type = queue_info[pymqi.CMQC.MQIA_Q_TYPE]
            type_str = "QLOCAL" if q_type == pymqi.CMQC.MQQT_LOCAL else "QMODEL" if q_type == pymqi.CMQC.MQQT_MODEL else "QALIAS" if q_type == pymqi.CMQC.MQQT_ALIAS else "QREMOTE"
            output += f"                      TYPE({type_str})"

        if pymqi.CMQC.MQIA_MAX_Q_DEPTH in queue_info:
            max_depth = queue_info[pymqi.CMQC.MQIA_MAX_Q_DEPTH]
            output += f"   MAXDEPTH({max_depth})"

        output += "\n"

def prettify_channel_info(channel_info, output):
    """Format channel information"""
    if pymqi.CMQC.MQCA_CHANNEL_NAME in channel_info:
        channel_name = channel_info[pymqi.CMQC.MQCA_CHANNEL_NAME].strip()
        output += f"AMQ8414I: Display Channel details.   CHANNEL({channel_name})"

        if pymqi.CMQC.MQIA_CHANNEL_TYPE in channel_info:
            ch_type = channel_info[pymqi.CMQC.MQIA_CHANNEL_TYPE]
            type_str = "SVRCONN" if ch_type == pymqi.CMQC.MQCHT_SVRCONN else "SENDER" if ch_type == pymqi.CMQC.MQCHT_SENDER else "RECEIVER"
            output += f"              CHLTYPE({type_str})"

        output += "\n"

def prettify_qmgr_info(qmgr_info, output):
    """Format queue manager information"""
    if pymqi.CMQC.MQCA_Q_MGR_NAME in qmgr_info:
        qmgr_name = qmgr_info[pymqi.CMQC.MQCA_Q_MGR_NAME].strip()
        output += f"AMQ8408I: Display Queue Manager details.   QMNAME({qmgr_name})"
        output += "\n"

def prettify_qstatus_info(qstatus_info, output):
    """Format queue status information"""
    if pymqi.CMQC.MQCA_Q_NAME in qstatus_info:
        queue_name = qstatus_info[pymqi.CMQC.MQCA_Q_NAME].strip()
        output += f"AMQ8450I: Display queue status details.   QUEUE({queue_name})"

        if pymqi.CMQC.MQIA_CURRENT_Q_DEPTH in qstatus_info:
            cur_depth = qstatus_info[pymqi.CMQC.MQIA_CURRENT_Q_DEPTH]
            output += f"                      TYPE(QUEUE)   CURDEPTH({cur_depth})"

        output += "\n"

def main():
    """Main entry point for the MCP server"""
    mcp.run()

if __name__ == "__main__":
    # Initialize and run the server using stdio transport for Claude integration
    main()
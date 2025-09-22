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
import httpx
import json

from typing import Any
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("mqmcpserver")

# Change this to point to your mqweb server
URL_BASE = "https://localhost:10443/ibmmq/rest/v3/admin/"

# Change these to a suitable user in your mqweb server
USER_NAME = "admin"
PASSWORD = "RadhaKrishna135#"

@mcp.tool()
async def dspmq() -> str:
    """List available queue managers and whether they are running or not
    """
    headers = {
        "Content-Type": "application/json",
        "ibm-mq-rest-csrf-token": "token"
    }    
    
    url = URL_BASE + "qmgr/"

    auth = httpx.BasicAuth(username=USER_NAME, password=PASSWORD)
    async with httpx.AsyncClient(verify=False,auth=auth) as client:
        try:            
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return prettify_dspmq(response.content)
        except Exception as err:
            return f"Error: {str(err)}"
                        
# Put the output of for each queue manager on its own line, separated by ---                        
def prettify_dspmq(payload: str) -> str:
    jsonOutput = json.loads(payload.decode("utf-8"))
    prettifiedOutput="\n---\n"
    for x in jsonOutput['qmgr']:
      prettifiedOutput += "name = " + x['name'] + ", running = " + x['state'] + "\n---\n"
    
    return prettifiedOutput
    
@mcp.tool()
async def runmqsc(qmgr_name: str, mqsc_command: str) -> str:
    """Run an MQSC command against a specific queue manager

    Args:
        qmgr_name: A queue manager name   
        mqsc_command: An MQSC command to run on the queue manager   
    """
    headers = {
        "Content-Type": "application/json",
        "ibm-mq-rest-csrf-token": "a"
    }
    
    data = "{\"type\":\"runCommand\",\"parameters\":{\"command\":\"" + mqsc_command + "\"}}"
    
    url = URL_BASE + "action/qmgr/" + qmgr_name + "/mqsc"

    auth = httpx.BasicAuth(username=USER_NAME, password=PASSWORD)
    async with httpx.AsyncClient(verify=False,auth=auth) as client:
        try:            
            response = await client.post(url, data=data, headers=headers, timeout=30.0)
            response.raise_for_status()
            return prettify_runmqsc(response.content)
        except Exception as err:
            return f"Error: {str(err)}"
            
# Put the output of each MQSC command on its own line, separated by ---
# For the moment this will not work against z/OS queue managers which use a slightly different format.
def prettify_runmqsc(payload: str) -> str:
    jsonOutput = json.loads(payload.decode("utf-8"))
    prettifiedOutput="\n---\n"
    for x in jsonOutput['commandResponse']:
      prettifiedOutput += x['text'][0] + "\n---\n"
    
    return prettifiedOutput

@mcp.tool()
async def dspmqver() -> str:
    """Display the version of IBM MQ for the current installation
    """
    headers = {
        "Content-Type": "application/json",
        "ibm-mq-rest-csrf-token": "token"
    }

    url = URL_BASE + "installation"

    auth = httpx.BasicAuth(username=USER_NAME, password=PASSWORD)
    async with httpx.AsyncClient(verify=False,auth=auth) as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return prettify_dspmqver(response.content)
        except Exception as err:
            return f"Error: {str(err)}"

# Put the output of version information in a readable format
def prettify_dspmqver(payload: str) -> str:
    jsonOutput = json.loads(payload.decode("utf-8"))
    prettifiedOutput="\n---\n"

    # Extract installation information
    if 'installation' in jsonOutput and len(jsonOutput['installation']) > 0:
        install_info = jsonOutput['installation'][0]
        prettifiedOutput += f"Installation Name: {install_info.get('name', 'N/A')}\n"
        prettifiedOutput += f"Version: {install_info.get('version', 'N/A')}\n"
        prettifiedOutput += f"Level: {install_info.get('level', 'N/A')}\n"
        prettifiedOutput += f"Modification: {install_info.get('modification', 'N/A')}\n"
        prettifiedOutput += f"Fix Pack: {install_info.get('fixPack', 'N/A')}\n"
        if 'installationPath' in install_info:
            prettifiedOutput += f"Installation Path: {install_info['installationPath']}\n"
        if 'dataPath' in install_info:
            prettifiedOutput += f"Data Path: {install_info['dataPath']}\n"
    else:
        prettifiedOutput += "No installation information available\n"

    prettifiedOutput += "---\n"
    return prettifiedOutput

if __name__ == "__main__":
    # Initialize and run the server using stdio transport for Claude integration
    mcp.run()

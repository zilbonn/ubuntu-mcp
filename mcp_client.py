#!/usr/bin/env python3
"""
MCP Client - Connects Claude to the Ubuntu command server
"""

import asyncio
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio
import requests
import json

# Server configuration
API_SERVER = "http://localhost:5000"

app = Server("ubuntu-command-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools"""
    return [
        Tool(
            name="execute_command",
            description="Execute any shell command on the Ubuntu machine",
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The shell command to execute"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Command timeout in seconds (default: 300)",
                        "default": 300
                    }
                },
                "required": ["command"]
            }
        ),
        Tool(
            name="server_health",
            description="Check if the command server is running",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls"""
    
    if name == "server_health":
        try:
            response = requests.get(f"{API_SERVER}/health", timeout=10)
            result = response.json()
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error connecting to server: {str(e)}"
            )]
    
    elif name == "execute_command":
        command = arguments.get("command")
        timeout = arguments.get("timeout", 300)
        
        try:
            response = requests.post(
                f"{API_SERVER}/execute",
                json={"command": command, "timeout": timeout},
                timeout=timeout + 10
            )
            result = response.json()
            
            # Format the output
            output = f"Command: {command}\n"
            output += f"Return Code: {result.get('return_code')}\n"
            output += f"Success: {result.get('success')}\n\n"
            
            if result.get('output'):
                output += f"Output:\n{result.get('output')}\n"
            
            if result.get('error'):
                output += f"\nError:\n{result.get('error')}\n"
            
            return [TextContent(type="text", text=output)]
            
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"Error executing command: {str(e)}"
            )]
    
    return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    """Run the MCP server"""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())

#!/bin/bash
# Start the MCP server (for Claude Desktop)

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup-macos.sh first."
    exit 1
fi

source venv/bin/activate
echo "Starting FCCS MCP Server..."
echo "This server communicates via stdio for Claude Desktop"
echo ""
python -m cli.mcp_server


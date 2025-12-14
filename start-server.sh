#!/bin/bash
# Start the web server

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup-macos.sh first."
    exit 1
fi

source venv/bin/activate
echo "Starting FCCS MCP Web Server..."
echo "Server will be available at http://localhost:8080"
echo "Press Ctrl+C to stop"
echo ""
python -m web.server


#!/bin/bash
# FCCS MCP Agentic Server - macOS Setup Script
# This script automates the setup process for macOS deployment

set -e

echo "========================================"
echo "FCCS MCP Agentic Server - macOS Setup"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed or not in PATH"
    echo "Please install Python 3.10+ using Homebrew:"
    echo "  brew install python@3.11"
    echo "Or download from https://www.python.org/downloads/"
    exit 1
fi

echo "[OK] Python found"
python3 --version

# Check Python version (3.10+)
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to create virtual environment"
        exit 1
    fi
    echo "[OK] Virtual environment created"
else
    echo "[OK] Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to activate virtual environment"
    exit 1
fi

# Upgrade pip
echo ""
echo "Upgrading pip..."
python -m pip install --upgrade pip --quiet || echo "[WARNING] Failed to upgrade pip, continuing anyway..."

# Install dependencies
echo ""
echo "Installing dependencies..."
echo "This may take a few minutes..."
pip install -e .
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    exit 1
fi
echo "[OK] Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file from template..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "[OK] .env file created"
        echo ""
        echo "[IMPORTANT] Please edit .env file with your configuration:"
        echo "  - Set FCCS_MOCK_MODE=true for development"
        echo "  - Configure DATABASE_URL (SQLite or PostgreSQL)"
        echo ""
        # Try to open with default editor
        if command -v open &> /dev/null; then
            echo "Opening .env file in default editor..."
            sleep 2
            open -a TextEdit .env 2>/dev/null || ${EDITOR:-nano} .env
        fi
    else
        echo "[WARNING] .env.example not found, skipping .env creation"
    fi
else
    echo "[OK] .env file already exists"
fi

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo ""
echo "1. If using PostgreSQL, initialize the database:"
echo "   python scripts/init_db.py"
echo ""
echo "2. Test the connection:"
echo "   python scripts/test_connection.py"
echo ""
echo "3. Start the server:"
echo "   python -m web.server"
echo ""
echo "4. Or run MCP server:"
echo "   python -m cli.mcp_server"
echo ""
echo "For more information, see MACOS_DEPLOYMENT.md"
echo ""


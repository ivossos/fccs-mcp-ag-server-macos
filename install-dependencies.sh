#!/bin/bash
# Quick script to install/update dependencies

echo "Installing/Updating dependencies..."
echo ""

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup-macos.sh first."
    exit 1
fi

source venv/bin/activate
pip install --upgrade pip
pip install -e .

echo ""
echo "[OK] Dependencies installed/updated"


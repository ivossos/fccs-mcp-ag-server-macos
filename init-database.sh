#!/bin/bash
# Initialize the database

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup-macos.sh first."
    exit 1
fi

source venv/bin/activate
echo "Initializing database..."
echo ""
python scripts/init_db.py
echo ""


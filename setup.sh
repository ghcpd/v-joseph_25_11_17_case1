#!/bin/bash
# Setup script for Inventory Management System
# This script sets up the Python virtual environment and installs dependencies

echo "============================================================"
echo "Inventory Management System - Setup Script"
echo "============================================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed or not in PATH"
    exit 1
fi

echo "[1/4] Checking Python version..."
python3 --version

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "[2/4] Creating virtual environment..."
    python3 -m venv .venv
else
    echo "[2/4] Virtual environment already exists"
fi

# Activate virtual environment
echo "[3/4] Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "[4/4] Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "============================================================"
echo "Setup completed successfully!"
echo ""
echo "To start the server, run:"
echo "  python app.py"
echo ""
echo "Then visit: http://localhost:5001"
echo "============================================================"

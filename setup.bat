@echo off
REM Setup script for Inventory Management System
REM This script sets up the Python virtual environment and installs dependencies

echo ============================================================
echo Inventory Management System - Setup Script
echo ============================================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

echo [1/4] Checking Python version...
python --version

REM Create virtual environment if it doesn't exist
if not exist ".venv" (
    echo [2/4] Creating virtual environment...
    python -m venv .venv
) else (
    echo [2/4] Virtual environment already exists
)

REM Activate virtual environment
echo [3/4] Activating virtual environment...
call .venv\Scripts\activate.bat

REM Install dependencies
echo [4/4] Installing dependencies...
pip install -r requirements.txt

echo.
echo ============================================================
echo Setup completed successfully!
echo.
echo To start the server, run:
echo   python app.py
echo.
echo Then visit: http://localhost:5001
echo ============================================================

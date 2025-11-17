@echo off
REM Test script for Inventory Management System
REM Demonstrates all API endpoints and populates the system with sample data

echo ============================================================
echo Inventory Management System - API Tests & Demo
echo ============================================================
echo.

REM Check if Flask is running
timeout /t 2 /nobreak >nul

python run_test.py

pause

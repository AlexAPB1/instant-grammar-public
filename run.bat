@echo off
echo Starting Instant Grammar...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from https://python.org
    pause
    exit /b 1
)

REM Check if config.ini exists
if not exist config.ini (
    echo ERROR: config.ini not found
    echo Please run setup.py first
    pause
    exit /b 1
)

REM Run the application
python instant_grammar.py

pause
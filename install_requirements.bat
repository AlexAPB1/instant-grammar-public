@echo off
echo Installing Instant Grammar Requirements...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from https://python.org
    pause
    exit /b 1
)

echo Python found. Installing packages...
echo.

REM Install requirements
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install some packages
    echo Try running this as Administrator
    pause
    exit /b 1
)

echo.
echo SUCCESS: All packages installed successfully!
echo.
echo Next steps:
echo 1. Edit config.ini and add your OpenAI API key
echo 2. Run: python instant_grammar.py
echo.

pause
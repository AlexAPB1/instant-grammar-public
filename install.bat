@echo off
echo Instant Grammar - Windows Installer
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Python found. Installing dependencies...
echo.

REM Install required packages
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install some packages
    echo Try running this as Administrator
    pause
    exit /b 1
)

echo.
echo Building executable...
echo.

REM Build the executable
python build_exe.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo SUCCESS: Instant Grammar executable created!
echo.
echo The application has been built in the 'InstantGrammar_Package' folder.
echo You can copy this folder anywhere on your computer and run InstantGrammar.exe
echo.

pause
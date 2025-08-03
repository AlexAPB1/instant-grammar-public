@echo off
title Instant Grammar - Complete Installation
color 0A

echo.
echo  ████████████████████████████████████████████████████████
echo  █                                                      █
echo  █              INSTANT GRAMMAR INSTALLER               █
echo  █           AI-Powered Text Rewriting Tool             █
echo  █                                                      █
echo  ████████████████████████████████████████████████████████
echo.

echo [1/4] Checking system requirements...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed
    echo.
    echo Please install Python 3.7 or higher from:
    echo https://python.org/downloads/
    echo.
    echo ⚠️  IMPORTANT: Check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Python found
)

REM Check pip
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: pip not found
    pause
    exit /b 1
) else (
    echo ✅ pip found
)

echo.
echo [2/4] Installing dependencies...
echo.

REM Upgrade pip
python -m pip install --upgrade pip --quiet

REM Install requirements
echo Installing required packages...
python -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo ❌ Failed to install requirements
    echo Try running as Administrator
    pause
    exit /b 1
) else (
    echo ✅ Dependencies installed
)

REM Install PyInstaller
echo Installing PyInstaller...
python -m pip install pyinstaller --quiet
if errorlevel 1 (
    echo ❌ Failed to install PyInstaller
    pause
    exit /b 1
) else (
    echo ✅ PyInstaller installed
)

echo.
echo [3/4] Building executable...
echo.

REM Build executable
python build_exe.py

if errorlevel 1 (
    echo ❌ Build failed
    pause
    exit /b 1
)

echo.
echo [4/4] Creating shortcuts...
echo.

REM Create shortcuts
python create_desktop_shortcut.py

echo.
echo  ████████████████████████████████████████████████████████
echo  █                                                      █
echo  █               INSTALLATION COMPLETE!                 █
echo  █                                                      █
echo  ████████████████████████████████████████████████████████
echo.
echo 🎉 Instant Grammar has been successfully installed!
echo.
echo 📁 Installation folder: InstantGrammar_Package\
echo 🚀 Executable: InstantGrammar.exe
echo 🖥️  Desktop shortcut: Instant Grammar
echo.
echo NEXT STEPS:
echo 1. Launch Instant Grammar from desktop shortcut
echo 2. Enter your OpenAI API key in the application
echo 3. Start rewriting text with Ctrl+Shift+R!
echo.
echo The application is now permanently installed on your PC.
echo You can copy the InstantGrammar_Package folder anywhere you like.
echo.

pause
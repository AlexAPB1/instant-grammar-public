@echo off
title Instant Grammar - Uninstaller
echo.
echo Instant Grammar Uninstaller
echo ===========================
echo.

set /p confirm="Are you sure you want to uninstall Instant Grammar? (y/N): "
if /i not "%confirm%"=="y" (
    echo Uninstallation cancelled.
    pause
    exit /b 0
)

echo.
echo Removing Instant Grammar...

REM Remove desktop shortcut
if exist "%USERPROFILE%\Desktop\Instant Grammar.lnk" (
    del "%USERPROFILE%\Desktop\Instant Grammar.lnk"
    echo ✓ Removed desktop shortcut
)

REM Remove Start Menu shortcut
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Instant Grammar.lnk" (
    del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Instant Grammar.lnk"
    echo ✓ Removed Start Menu shortcut
)

REM Note about manual cleanup
echo.
echo ✓ Shortcuts removed successfully
echo.
echo NOTE: The application files in 'InstantGrammar_Package' folder
echo and any configuration files need to be manually deleted.
echo.
echo Uninstallation complete!
pause
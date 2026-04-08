@echo off
REM RentFlow Quick Setup Script for Windows

echo.
echo ============================================================
echo   RentFlow Database Setup
echo ============================================================
echo.

REM Check if virtual environment is activated
python -c "import sys; sys.exit(0 if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix) else 1)" 2>nul
if errorlevel 1 (
    echo [WARNING] Virtual environment not activated!
    echo.
    echo Please activate your virtual environment first:
    echo   venv\Scripts\activate
    echo.
    echo Then run this script again.
    pause
    exit /b 1
)

echo [INFO] Virtual environment detected
echo.

REM Run PowerShell setup script
powershell -ExecutionPolicy Bypass -File setup_db.ps1

if errorlevel 1 (
    echo.
    echo [ERROR] Setup failed. Please check the errors above.
    pause
    exit /b 1
)

echo.
echo Press any key to exit...
pause >nul

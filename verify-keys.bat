@echo off
echo ========================================
echo Access Key Verification Tool
echo ========================================
echo.

if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    pause
    exit /b 1
)

if not exist ".env" (
    echo [ERROR] .env file not found!
    pause
    exit /b 1
)

call venv\Scripts\activate.bat
python verify_keys.py

pause

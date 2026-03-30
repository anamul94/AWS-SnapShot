@echo off
REM Quick test of AWS credentials loading

echo Testing AWS credentials from .env file...
echo.

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Activate virtual environment and run test
call venv\Scripts\activate.bat
python test_credentials.py

pause

@echo off
REM Debug AWS credentials in .env file

echo ========================================
echo AWS Credential Debugging Tool
echo ========================================
echo.

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Check if .env exists
if not exist ".env" (
    echo [ERROR] .env file not found!
    echo.
    echo Please create .env file:
    echo 1. copy .env.example .env
    echo 2. Edit .env with your AWS credentials
    pause
    exit /b 1
)

REM Activate virtual environment and run debug
call venv\Scripts\activate.bat
python debug_credentials.py

pause

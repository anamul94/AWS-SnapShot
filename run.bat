@echo off
REM Windows run script for AWS Snapshot Manager

echo Starting AWS Snapshot Manager...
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

REM Activate virtual environment and run Streamlit
call venv\Scripts\activate.bat
streamlit run app.py

pause

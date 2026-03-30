# PowerShell run script for AWS Snapshot Manager

Write-Host "Starting AWS Snapshot Manager..." -ForegroundColor Cyan
Write-Host ""

# Check if venv exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "[ERROR] Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup.ps1 first" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "[ERROR] .env file not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create .env file:" -ForegroundColor Yellow
    Write-Host "1. Copy-Item .env.example .env" -ForegroundColor Gray
    Write-Host "2. Edit .env with your AWS credentials" -ForegroundColor Gray
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate virtual environment and run Streamlit
& ".\venv\Scripts\Activate.ps1"
streamlit run app.py

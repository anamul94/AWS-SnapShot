@echo off
REM Windows cleanup script

echo ========================================
echo Cleaning up project files...
echo ========================================
echo.

REM Remove virtual environment
if exist "venv" (
    echo Removing virtual environment...
    rmdir /s /q venv
)

REM Remove Python cache files
echo Removing Python cache files...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
del /s /q *.pyc 2>nul
for /d /r . %%d in (*.egg-info) do @if exist "%%d" rmdir /s /q "%%d"

echo.
echo Cleanup complete!
echo.
pause

@echo off
rem Cognify - one command to run the demo.
rem Usage:  run.bat          (double-click or from cmd)
rem         run.bat reset    (fresh database, reseeded cohort)

setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python is not on PATH. Install Python 3.10+ and try again.
    exit /b 1
)

python -c "import fastapi, sympy, uvicorn, multipart" >nul 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    python -m pip install -r requirements.txt
    if errorlevel 1 exit /b 1
)

if /i "%~1"=="reset" (
    del /q cognify.db cognify.db-shm cognify.db-wal >nul 2>nul
    echo Database cleared; the cohort will be reseeded.
)

echo.
echo   Cognify - the tutor that proves where the line broke
echo   http://127.0.0.1:8000   (Ctrl+C to stop)
echo.

start "" cmd /c "timeout /t 3 >nul & start "" http://127.0.0.1:8000"
python -m app.main

@echo off
cd /d "%~dp0engine"
py -3.11 -V >nul 2>&1 || (echo Python 3.11 belum terpasang. & pause & exit /b 1)
if exist .venv\Scripts\python.exe .venv\Scripts\python -c "import sys;sys.exit(sys.version_info[:2]!=(3,11))" || rmdir /s /q .venv
if not exist .venv py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -q -r requirements.txt || (echo Instalasi gagal. & pause & exit /b 1)
start "" http://localhost:8000
.venv\Scripts\python -m uvicorn main:app --port 8000
pause

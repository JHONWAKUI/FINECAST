@echo off
cd /d "%~dp0engine"
py -3.11 -V >nul 2>&1 || (echo Python 3.11 belum terpasang. & pause & exit /b 1)
if not exist .venv py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -q -r requirements.txt || (echo Instalasi gagal. & pause & exit /b 1)
echo.
echo === Pindahkan data lokal (finecast.db) ke Supabase ===
.venv\Scripts\python ..\scripts\pindah_ke_supabase.py --buat-skema %*
echo.
pause

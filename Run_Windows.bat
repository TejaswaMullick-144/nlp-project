@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto ready
where py >nul 2>&1
if errorlevel 1 (
 python -m venv .venv
) else (
 py -3 -m venv .venv
)
if errorlevel 1 goto fail
:ready
set "P=.venv\Scripts\python.exe"
"%P%" -m pip install -r requirements.txt || goto fail
"%P%" manage.py migrate || goto fail
echo Open http://127.0.0.1:8000/ in your browser
"%P%" manage.py runserver
:fail
pause

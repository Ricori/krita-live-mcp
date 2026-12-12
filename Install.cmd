@echo off
setlocal
cd /d "%~dp0" || exit /b 1
python -B -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>nul
if errorlevel 1 (
  echo Python 3.11+ is required. Install Python and add python.exe to PATH.
  pause
  exit /b 1
)
python -B install.py
set "result=%errorlevel%"
pause
exit /b %result%

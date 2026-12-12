@echo off
cd /d "%~dp0"
python -B -u summer.py
if errorlevel 1 pause

@echo off
cd /d "%~dp0"
python -B -u portrait.py
if errorlevel 1 pause

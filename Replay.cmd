@echo off
cd /d "%~dp0"
python -B eye.py
if errorlevel 1 pause

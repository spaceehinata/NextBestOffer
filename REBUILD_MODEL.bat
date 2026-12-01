@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Please run RUN_WINDOWS.bat first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" train.py
pause

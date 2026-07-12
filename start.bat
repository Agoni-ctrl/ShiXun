@echo off
setlocal
title ShiXun Backend
cd /d "%~dp0"

if not exist .venv\Scripts\python.exe (
  echo Creating Python virtual environment...
  python -m venv .venv
  call .venv\Scripts\activate
  python -m pip install -r requirements.txt
) else (
  call .venv\Scripts\activate
)

if not defined DASHSCOPE_API_KEY (
  echo Note: DASHSCOPE_API_KEY is not set. User management is available, but AI chat is disabled.
)

if not defined MYSQL_HOST set MYSQL_HOST=127.0.0.1
if not defined MYSQL_PORT set MYSQL_PORT=3306
if not defined MYSQL_USER set MYSQL_USER=root
if not defined MYSQL_DATABASE set MYSQL_DATABASE=shixun

if not defined MYSQL_PASSWORD (
  echo Warning: MYSQL_PASSWORD is not set.
  echo If your MySQL account needs a password, run these first in the same terminal:
  echo   set MYSQL_PASSWORD=your_password
  echo or in PowerShell:
  echo   $env:MYSQL_PASSWORD="your_password"
)

echo Starting backend on http://127.0.0.1:5005
python api_server.py
if errorlevel 1 (
  echo.
  echo Backend failed to start. Please check the error above.
  echo Common causes:
  echo 1. MySQL is not running.
  echo 2. MYSQL_USER or MYSQL_PASSWORD is incorrect.
  echo 3. DASHSCOPE_API_KEY is missing ^(AI chat only^).
)
pause

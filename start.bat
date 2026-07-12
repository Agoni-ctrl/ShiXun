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

echo Backend is running at http://127.0.0.1:5005
python api_server.py
pause

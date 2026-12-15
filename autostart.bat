@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"

echo [INFO] 项目目录: %CD%
echo [INFO] 使用解释器: %PY%
echo [INFO] 服务地址: http://127.0.0.1:8000
echo.

"%PY%" main.py

echo.
echo [INFO] 服务已退出。若上方出现报错，请先执行：
echo        %PY% -m pip install -r requirements.txt
pause >nul

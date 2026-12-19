@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [X] 未找到虚拟环境 .venv\Scripts\python.exe
    pause
    exit /b 1
)

".venv\Scripts\python.exe" start.py %*
if errorlevel 1 (
    echo.
    echo [X] 启动失败，请查看上方报错信息。
)
pause

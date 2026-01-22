@echo off
chcp 65001 >nul

REM ============================================================
REM 快速渲染 - 直接从 input 目录的 JSON 规划生成图片
REM 用法: quick.bat plan.json [--only Fig1]
REM ============================================================

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

if "%~1"=="" (
    echo 用法: quick.bat 规划文件.json [--only Fig1,Fig2]
    echo.
    echo input 目录文件:
    dir /b input\*.json 2>nul || echo   (无 JSON 文件)
    goto :eof
)

set "ONLY_FLAG="
if "%~2"=="--only" set "ONLY_FLAG=--only %~3"

python scripts\nbt.py render --plan "input\%~1" --output-dir output %ONLY_FLAG%

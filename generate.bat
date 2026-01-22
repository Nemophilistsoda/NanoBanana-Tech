@echo off
setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
set "INPUT_DIR=%SCRIPT_DIR%input"
set "OUTPUT_DIR=%SCRIPT_DIR%output"

if "%~1"=="" (
    echo.
    echo  NanoBanana Tech - Quick Generate
    echo  =================================
    echo.
    echo  Usage:
    echo    .\generate.bat filename
    echo    .\generate.bat filename --only Fig1,Fig2
    echo.
    echo  Input dir: %INPUT_DIR%
    echo  Output dir: %OUTPUT_DIR%
    echo.
    echo  Files in input:
    dir /b "%INPUT_DIR%" 2>nul
    if errorlevel 1 echo    [empty]
    echo.
    goto :eof
)

set "INPUT_FILE=%INPUT_DIR%\%~1"
set "ONLY_FLAG="

if not "%~2"=="" (
    if "%~2"=="--only" (
        set "ONLY_FLAG=--only %~3"
    )
)

if not exist "%INPUT_FILE%" (
    echo [Error] File not found: %INPUT_FILE%
    echo.
    echo Available files in input:
    dir /b "%INPUT_DIR%" 2>nul
    goto :eof
)

echo.
echo ========================================
echo  Input: %~1
echo  Output: %OUTPUT_DIR%
echo ========================================
echo.

cd /d "%SCRIPT_DIR%"

if /i "%~x1"==".json" (
    echo [Mode] Render from plan JSON
    python scripts\nbt.py render --plan "%INPUT_FILE%" --output-dir "%OUTPUT_DIR%" %ONLY_FLAG%
    goto :done
)

echo [Step 1/2] Planning...
set "PLAN_FILE=%OUTPUT_DIR%\plan_temp.json"
python scripts\nbt.py plan --input "%INPUT_FILE%" --out "%PLAN_FILE%"

if errorlevel 1 (
    echo [Error] Planning failed
    goto :eof
)

echo.
echo [Step 2/2] Rendering...
python scripts\nbt.py render --plan "%PLAN_FILE%" --output-dir "%OUTPUT_DIR%" %ONLY_FLAG%

:done
echo.
echo ========================================
echo  Done! Check: %OUTPUT_DIR%
echo ========================================

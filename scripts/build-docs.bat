@echo off
REM Documentation Build Script for Windows
REM This script builds the project documentation using Sphinx

python scripts/build_docs.py
if %ERRORLEVEL% NEQ 0 (
    echo Documentation build failed!
    exit /b 1
)
exit /b 0

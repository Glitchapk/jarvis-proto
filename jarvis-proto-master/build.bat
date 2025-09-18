@echo off
title Jarvis AI Agent - Build Script
echo.
echo ========================================
echo   JARVIS AI AGENT - BUILD SCRIPT
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found in PATH
    echo Please install Python 3.8+ and add it to your PATH
    echo.
    pause
    exit /b 1
)

echo Python found, starting build process...
echo.

REM Run the Python build script
python build_executable.py

if %errorlevel% neq 0 (
    echo.
    echo BUILD FAILED! See errors above.
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   BUILD COMPLETED SUCCESSFULLY!
echo ========================================
echo.
echo The executable is ready in the dist folder.
echo.
pause
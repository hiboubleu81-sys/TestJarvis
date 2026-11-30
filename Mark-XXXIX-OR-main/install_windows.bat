@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
    echo Python Launcher not found. Install Python 3.11 or 3.12 x64 first.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    py -3.11 --version >nul 2>nul
    if not errorlevel 1 (
        py -3.11 -m venv .venv
        if errorlevel 1 goto :error
    ) else (
        py -3.12 --version >nul 2>nul
        if errorlevel 1 (
            echo Python 3.11 or 3.12 not found. Install one of them and retry.
            pause
            exit /b 1
        )
        py -3.12 -m venv .venv
        if errorlevel 1 goto :error
    )
)

call ".venv\Scripts\activate.bat"
python setup.py
if errorlevel 1 goto :error

echo.
echo Installation complete. Starting JARVIS...
python main.py
if errorlevel 1 goto :error
exit /b 0

:error
echo.
echo Installation or launch failed. Read the error displayed above.
pause
exit /b 1

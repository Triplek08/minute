@echo off
rem Minute - sets up and starts the app on Windows.
rem Double-click this file. The first run takes a few minutes.
setlocal
cd /d "%~dp0"

if not exist "app.py" (
    echo This file must stay in the project folder, next to app.py.
    echo If you opened it from inside a ZIP file, extract the ZIP first.
    if not defined MINUTE_SETUP_ONLY pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Setting up Python for this project. This only happens once.
    py -3 -m venv .venv 2>nul
    if not exist ".venv\Scripts\python.exe" python -m venv .venv 2>nul
)
if not exist ".venv\Scripts\python.exe" (
    echo.
    echo Python was not found on this computer.
    echo Install Python 3.10 or newer from https://www.python.org/downloads/
    echo In the installer, tick "Add python.exe to PATH". Then run this file again.
    if not defined MINUTE_SETUP_ONLY pause
    exit /b 1
)

".venv\Scripts\python.exe" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo.
    echo This project needs Python 3.10 or newer, and this computer has an older one.
    echo Install a newer Python from https://www.python.org/downloads/
    echo Then delete the .venv folder and run this file again.
    if not defined MINUTE_SETUP_ONLY pause
    exit /b 1
)

if not exist ".venv\minute-ready.txt" (
    echo Installing the packages the app needs. This can take a few minutes.
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 (
        echo.
        echo The packages could not be installed.
        echo Check your internet connection and run this file again.
        if not defined MINUTE_SETUP_ONLY pause
        exit /b 1
    )
    echo ready> ".venv\minute-ready.txt"
)

if not exist "models\delivery_time_model.joblib" (
    echo Training the model. This takes under a minute.
    ".venv\Scripts\python.exe" -m src.train >nul
    if errorlevel 1 (
        echo.
        echo The model could not be trained. Run this command to see why:
        echo .venv\Scripts\python.exe -m src.train
        if not defined MINUTE_SETUP_ONLY pause
        exit /b 1
    )
)

if defined MINUTE_SETUP_ONLY (
    echo Setup finished.
    exit /b 0
)

echo.
echo Starting Minute. Your browser will open in a moment.
echo If you are asked for an email, just press Enter.
echo To stop the app, close this window.
echo.
".venv\Scripts\python.exe" -m streamlit run app.py
pause

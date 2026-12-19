@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [PipeIQ] Creating Python 3.11 virtual environment...
    py -3.11 -m venv .venv
    if errorlevel 1 (
        echo Could not create the virtual environment. Confirm Python 3.11 is installed and available as py -3.11.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
python -c "import streamlit, numpy, pandas, plotly, reportlab" >nul 2>&1
if errorlevel 1 (
    echo [PipeIQ] Installing dependencies from requirements.txt...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    if errorlevel 1 (
        echo Dependency installation failed. Check your internet connection and requirements.txt.
        pause
        exit /b 1
    )
)

streamlit run app.py

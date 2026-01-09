@echo off

if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv

    echo Installing dependencies...
    call venv\Scripts\activate
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

echo Starting Payroll Calculator...
streamlit run payroll_app.py

pause

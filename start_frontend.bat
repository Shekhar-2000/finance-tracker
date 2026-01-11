@echo off
cd /d "%~dp0"
echo Starting Finance Tracker Frontend...
echo.
echo Make sure the FastAPI backend is running on http://localhost:8000
echo.
echo Frontend will be available at: http://localhost:8501
echo.
python -m streamlit run frontend/main.py
pause

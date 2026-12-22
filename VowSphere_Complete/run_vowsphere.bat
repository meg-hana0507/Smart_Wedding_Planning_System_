@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

python -m streamlit run app.py
if errorlevel 1 (
    echo.
    echo VowSphere did not start. Read README_FIRST.txt and run check_vowsphere.py.
    pause
)
endlocal

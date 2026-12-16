@echo off
REM SaNura — double-click to start (Windows).
REM Serves the frontend + API together at http://127.0.0.1:8000/
cd /d "%~dp0"

if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo No venv folder found. Creating one and installing requirements...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)

if not exist models\cnn_best.keras if not exist models\cnn_best.h5 (
    echo.
    echo WARNING: No model file in models\ folder.
    echo Put cnn_best.keras into:  %~dp0models\
    echo The app will open, but scanning will say "Model not loaded".
    echo Tip: check-model.bat double-click korle problem-ta bole dibe.
    echo.
)

echo Starting SaNura... open http://127.0.0.1:8000/ in your browser.
echo Press Ctrl+C to stop.
uvicorn app.main:app --reload
pause

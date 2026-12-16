@echo off
REM SaNura model check — double-click korlei model file thik ache kina bole dibe.
cd /d "%~dp0"
if exist venv\Scripts\python.exe (
    venv\Scripts\python.exe check_model.py %*
) else (
    python check_model.py %*
)
echo.
pause

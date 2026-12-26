@echo off
setlocal
python "%~dp0..\..\action_make_layered.py" "%~dp0."
if errorlevel 1 (
    echo Could not rebuild the stack. Check the error above.
    if not defined CI pause
    exit /b 1
)

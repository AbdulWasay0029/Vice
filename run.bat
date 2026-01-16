@echo off
echo Starting Jarvis Assistant...
"C:\Users\guper\AppData\Local\Programs\Python\Python314\python.exe" main.py
if %errorlevel% neq 0 (
    echo.
    echo Jarvis crashed or exited with an error.
    pause
)

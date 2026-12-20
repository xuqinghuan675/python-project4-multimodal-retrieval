@echo off
cd /d "%~dp0"
echo Open http://127.0.0.1:8000 after the application starts.
python -m uvicorn web_app:app --host 127.0.0.1 --port 8000
pause

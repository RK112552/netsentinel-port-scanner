@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --windowed --onefile --distpath . --name NetSentinel app.py
if errorlevel 1 (
  echo Build failed. See the error above.
  pause
  exit /b 1
)
echo Desktop app created at NetSentinel.exe
pause

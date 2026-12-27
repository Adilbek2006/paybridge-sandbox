@echo off
rem AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
rem Double-click to start the demo on Windows. Needs Python 3.12 or newer, no Docker.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv || goto :error
if not exist .venv\installed.txt (
  echo Installing packages, 1-3 minutes, only the first time...
  .venv\Scripts\python.exe -m pip install -q -e ".[demo]" || goto :error
  echo ok> .venv\installed.txt
)
.venv\Scripts\python.exe scripts\demo.py %*
pause
exit /b
:error
echo Something went wrong. See the message above.
pause

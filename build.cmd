@echo off
setlocal
cd /d "%~dp0"
call "%~dp0run.cmd" --check || exit /b 1
"%LOCALAPPDATA%\My-TODOs\venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements-build.txt || exit /b 1
"%LOCALAPPDATA%\My-TODOs\venv\Scripts\python.exe" -X utf8 -m PyInstaller --noconfirm --onefile --windowed --name My-TODOs --distpath . --add-data "icons/icons.dat:icons" start.py

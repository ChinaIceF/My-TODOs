@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONUTF8=1"
set "VENV=%LOCALAPPDATA%\My-TODOs\venv"
set "PY=%VENV%\Scripts\python.exe"
if exist "%PY%" goto install
where py >nul 2>nul
if errorlevel 1 (
    python -m venv "%VENV%" || goto failed
) else (
    py -3.12 -m venv "%VENV%" || goto failed
)
:install
"%PY%" -m pip install --quiet --disable-pip-version-check --only-binary=:all: -r requirements.txt || goto failed
"%PY%" start.py %* || goto failed
exit /b 0
:failed
echo Startup failed. Check Python 3.12 x64 and the errors above.
if /i not "%~1"=="--check" pause
exit /b 1

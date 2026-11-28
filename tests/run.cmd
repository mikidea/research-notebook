@echo off
rem Double-click to test mm/ and sum/ pages. First run sets itself up (takes a minute).
rem Keep this file ASCII-only: cmd mis-parses non-ASCII text. Thai output comes from check_pages.py.
chcp 65001 >nul
cd /d "%~dp0"
set PYV=.venv\Scripts\python.exe

where python >nul 2>nul
if errorlevel 1 goto nopython

if exist %PYV% goto havevenv
echo [first run] creating environment...
python -m venv .venv
if errorlevel 1 goto fail
%PYV% -m pip install -q playwright
if errorlevel 1 goto fail

:havevenv
%PYV% -c "import os,sys;from playwright.sync_api import sync_playwright as s;p=s().start();sys.exit(0 if os.path.exists(p.chromium.executable_path) else 1)" >nul 2>nul
if not errorlevel 1 goto runtests
echo [first run] downloading test browser (one time)...
%PYV% -m playwright install chromium
if errorlevel 1 goto fail

:runtests
%PYV% -I check_pages.py
set RESULT=%errorlevel%
if "%1"=="nopause" exit /b %RESULT%
if exist shots start "" shots
pause
exit /b %RESULT%

:nopython
echo Python not found. Please install Python first.
set RESULT=1
goto end

:fail
echo Setup failed. See messages above.
set RESULT=1

:end
if not "%1"=="nopause" pause
exit /b %RESULT%

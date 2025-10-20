@echo off
setlocal

REM Run Workbench (starting venv) for Windows

REM Check that the version of python is sufficient
for /f "tokens=2 delims= " %%v in ('python --version 2^>^&1') do set PYVER=%%v

REM Split version into major and minor
for /f "tokens=1,2 delims=." %%a in ("%PYVER%") do (
    set MAJOR=%%a
    set MINOR=%%b
)

REM Confirm version is >= 3.11
set PYVER311=0
if %MAJOR% GEQ 4 (
    set PYVER311=1
) else if %MAJOR% EQU 3 (
    if %MINOR% GEQ 11 (
        set PYVER311=1
    )
)
if %PYVER311% EQU 0 (
echo ERROR: Install python 3.11 or above. You have the following versions installed...
py.exe -0
exit /b 0
)

REM Change to the folder containing this batch file.
REM   source: https://serverfault.com/questions/95686/change-current-directory-to-the-batch-file-directory
pushd "%~dp0"

REM Create venv if it hasn't already been created, and install the requirements
IF NOT EXIST venv (
python -m venv venv
call .\venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
) ELSE (
call .\venv\Scripts\activate
)

pushd src
python ./glass_ui.py
popd
call .\venv\Scripts\deactivate
popd

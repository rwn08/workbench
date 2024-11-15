REM Run Workbench (starting venv) for Windows

REM Change to the folder this file is in.
REM   source: https://serverfault.com/questions/95686/change-current-directory-to-the-batch-file-directory
cd /D "%~dp0"

call .\venv\Scripts\activate
call cd src
call python3 ./glass_ui.py
call cd ..

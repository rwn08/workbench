REM One-time setup script for Windows

REM Change to the folder this file is in.
REM   source: https://serverfault.com/questions/95686/change-current-directory-to-the-batch-file-directory
cd /D "%~dp0"

python3 --version
echo (Check that you have python 3.11.x)

python3 -m venv venv
.\venv\Scripts\activate

REM Apparently (I've not tested), but Win doesn't let files update themselves, so pip is updated via Python.
python3 -m pip install --upgrade pip
pip install -r requirements.txt

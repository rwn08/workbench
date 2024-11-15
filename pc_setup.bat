REM One-time setup script for Mac

REM Change to the folder this file is in.
REM   source: https://serverfault.com/questions/95686/change-current-directory-to-the-batch-file-directory
cd /D "%~dp0"

python3 -m pip install --upgrade pip
python3 --version
echo (Check that you have python 3.11.x)

python3 -m venv venv
.\venv\Scripts\activate

REM pip install --upgrade pip
pip install -r requirements.txt

@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv
)
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist ".env" (
  copy ".env.example" ".env"
  echo.
  echo UZUPELNIJ TOMDOM_API_TOKEN w pliku .env i uruchom ponownie.
  pause
  exit /b 1
)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

@echo off
setlocal
cd /d "%~dp0"
title TOMDOM CORE - uruchamianie

echo ========================================
echo          TOMDOM CORE
echo ========================================
echo.

REM Utworz srodowisko Pythona tylko przy pierwszym uruchomieniu.
if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Tworzenie srodowiska Python...
  py -3 -m venv .venv
  if errorlevel 1 (
    echo BLAD: Nie znaleziono Pythona 3.11 lub nowszego.
    echo Zainstaluj Python z https://www.python.org/downloads/
    pause
    exit /b 1
  )
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
  echo BLAD: Nie mozna aktywowac srodowiska Python.
  pause
  exit /b 1
)

REM Zachowaj istniejacy plik .env i token. Wygeneruj konfiguracje tylko raz.
if not exist ".env" (
  copy ".env.example" ".env" >nul
  if errorlevel 1 (
    echo BLAD: Brak pliku .env.example.
    pause
    exit /b 1
  )
)

REM Automatycznie zastap token przykladowy prawdziwym losowym tokenem.
".venv\Scripts\python.exe" -c "from pathlib import Path; import secrets; p=Path('.env'); s=p.read_text(encoding='utf-8'); old='TOMDOM_API_TOKEN=replace-with-a-long-random-secret'; s=s.replace(old, 'TOMDOM_API_TOKEN='+secrets.token_urlsafe(48)); p.write_text(s, encoding='utf-8')"
if errorlevel 1 (
  echo BLAD: Nie mozna przygotowac tokenu API.
  pause
  exit /b 1
)

echo [2/4] Sprawdzanie zaleznosci...
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
  echo BLAD: Nie udalo sie zainstalowac zaleznosci.
  pause
  exit /b 1
)

echo [3/4] Token dostepu:
".venv\Scripts\python.exe" -c "from pathlib import Path; print(next(x.split('=',1)[1] for x in Path('.env').read_text(encoding='utf-8').splitlines() if x.startswith('TOMDOM_API_TOKEN=')))"
echo.
echo Wklej powyzszy token w panelu TOMDOM CORE.
echo [4/4] Uruchamianie serwera...
start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 3; Start-Process 'http://127.0.0.1:8000'"
".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
echo.
echo Serwer zostal zatrzymany. Sprawdz komunikaty bledu powyzej.
pause

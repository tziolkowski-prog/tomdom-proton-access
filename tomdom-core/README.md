# TOMDOM CORE

Oddzielny system firmy TOMDOM. Nie modyfikuje istniejącej aplikacji Proton Access.

## Uruchomienie na laptopie (Windows)
1. Zainstaluj Python 3.11 lub nowszy.
2. Pobierz katalog `tomdom-core` z tej gałęzi na laptop.
3. Uruchom `run_windows.bat`. Przy pierwszym uruchomieniu utworzy środowisko i zainstaluje zależności.
4. Skrypt utworzy `.env` z szablonu i zatrzyma się. Wygeneruj długi losowy token i wpisz go jako `TOMDOM_API_TOKEN` w `.env`.
5. Uruchom ponownie `run_windows.bat`.
6. Kontrola: `http://127.0.0.1:8000/health`. Dokumentacja API: `http://127.0.0.1:8000/docs`.

Token wygenerujesz poleceniem:
`py -c "import secrets; print(secrets.token_urlsafe(48))"`

## API
Endpointy `/api/*` wymagają nagłówka `Authorization: Bearer TWÓJ_TOKEN`.

Przykładowe dodanie zlecenia:
```bash
curl -X POST http://127.0.0.1:8000/api/leads ^
  -H "Authorization: Bearer TWÓJ_TOKEN" ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Remont lokalu\",\"source_name\":\"BIP\",\"source_url\":\"https://example.org/zamowienie/1\",\"location\":\"Bartoszyce\",\"latitude\":54.25,\"longitude\":20.80}"
```

## Zaimplementowane
- lokalna baza SQLite tworzona automatycznie;
- rejestr zleceń, statusy i eksport CSV;
- blokada duplikatów po URL;
- obliczanie odległości metodą Haversine;
- odrzucanie współrzędnych poza skonfigurowanym limitem;
- brak współrzędnych oznacza ocenę WARUNKOWE;
- wstępna ocena GO / WARUNKOWE / NO-GO.

## Ograniczenia
- Nie uruchomiono backendu na laptopie. GitHub nie daje temu procesowi dostępu do Twojego dysku.
- Host jest domyślnie ustawiony na 127.0.0.1. Serwer nie jest wystawiony do sieci ani internetu.
- Automatyczne pobieranie z BIP/LOKUM, geokodowanie, PWA, konta użytkowników, CRM i pozostałe moduły są kolejnymi etapami.
- Punkt bazowy Bartoszyc w `.env.example` jest przybliżony i trzeba go zweryfikować przed użyciem odległości jako rozstrzygającej.
- Ocena GO jest wstępna i nie gwarantuje rentowności.

## Testy
`python -m unittest discover -s tests`


## Ewidencja godzin pracy

Panel TOMDOM CORE zawiera teraz sekcję „Ewidencja godzin pracy”.

Dostępne endpointy (wymagają nagłówka `Authorization: Bearer TWÓJ_TOKEN`):
- `POST /api/time-entries` — dodanie wpisu pracownika i budowy;
- `GET /api/time-entries` — lista wpisów, filtrowanie po pracowniku, budowie, dacie i statusie;
- `GET /api/time-entries/summary` — podsumowanie godzin pracowników;
- `PATCH /api/time-entries/{id}/status` — zatwierdzenie lub odrzucenie wpisu;
- `GET /api/time-entries.csv` — eksport ewidencji do CSV.

Obliczanie uwzględnia przerwę oraz zmianę nocną przechodzącą przez północ. Nowe wpisy otrzymują status `pending`; zatwierdzone godziny są liczone osobno. Dane są przechowywane w tej samej bazie SQLite TOMDOM.

Testy: `python -m unittest discover -s tests`.

Uwaga: to jest moduł ewidencji w panelu administracyjnym zabezpieczonym wspólnym tokenem API. Indywidualne konta pracowników, ich osobne logowanie i wdrożenie na laptopie wymagają kolejnego etapu oraz dostępu do środowiska docelowego. Zmiany w gałęzi GitHub nie aktualizują automatycznie działającego serwera ani aplikacji na telefonie.

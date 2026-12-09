# TOMDOM CORE

Oddzielny fundament systemu operacyjnego firmy TOMDOM. Istniejąca aplikacja TOMDOM Proton Access pozostaje nietknięta. Ten katalog jest początkiem osobnego backendu uruchamianego na laptopie pełniącym rolę serwera.

## Założenia
- Serwer główny: laptop z Windows.
- Dostęp: przeglądarka na laptopie i telefonie w tej samej sieci; późniejsza synchronizacja zdalna dopiero po wdrożeniu bezpiecznego dostępu.
- Dane: lokalna baza SQLite na start, z migracją do PostgreSQL, jeśli skala tego wymaga.
- Backend: Python + FastAPI.
- Interfejs: responsywna aplikacja webowa/PWA.
- Obszar zleceń: Bartoszyce i maksymalnie 20 km. Ograniczenie ma być egzekwowane po stronie backendu, nie tylko filtrem ekranu.
- Źródła zleceń: bezpłatne i publiczne źródła, w tym BIP i LOKUM. Bez Oferteo i płatnych baz.
- Żadne klucze API, hasła ani dane logowania nie mogą trafiać do repozytorium.

## Moduły docelowe
1. Lead Hunter: pobieranie ogłoszeń, deduplikacja, terminy, zakresy, kontakty, źródło i data sprawdzenia.
2. Ocena zlecenia: GO / WARUNKOWE / NO-GO wraz z uzasadnieniem i ryzykami.
3. CRM: kontrahenci, kontakty, historia rozmów, statusy i przypomnienia.
4. Oferty i wyceny: pozycje robocizny, materiały, VAT, marża, wersje ofert i eksport PDF.
5. Projekty i budowy: etapy, harmonogramy, protokoły, zdjęcia i odbiory.
6. Zespół: pracownicy, przypisanie do budów, obecności i rozliczenia.
7. Magazyn i sprzęt: narzędzia, lokalizacje, wydania, zwroty i serwis.
8. Finanse: faktury, należności, koszty i przepływy; bez automatycznego wykonywania przelewów.
9. Panel serwera: stan usług, kopie zapasowe, logi i zdrowie bazy.

## Zasady bezpieczeństwa
- Domyślnie nasłuch tylko w sieci lokalnej.
- Nie wystawiać portów serwera bez HTTPS, uwierzytelniania i przeglądu bezpieczeństwa.
- Hasła przechowywać wyłącznie jako bezpieczne hashe.
- Kopie bazy wykonywać automatycznie i okresowo sprawdzać możliwość odtworzenia.
- Każda zmiana danych firmowych ma mieć znacznik czasu i użytkownika.
- Integracje zewnętrzne działają z minimalnymi uprawnieniami.

## Kolejność budowy
1. Backend, konfiguracja, baza i testy.
2. Logowanie, role i panel administracyjny.
3. Rejestr zleceń oraz import ręczny/CSV.
4. Adaptery źródeł publicznych i harmonogram skanowania.
5. CRM, oferty, projekty, zespół i magazyn.
6. PWA i synchronizacja telefonu.
7. Monitoring, kopie zapasowe i instalator Windows.

## Status
To dokumentacja startowa. Nie oznacza jeszcze, że serwer został uruchomiony, baza utworzona na laptopie ani że źródła ogłoszeń są już podłączone.

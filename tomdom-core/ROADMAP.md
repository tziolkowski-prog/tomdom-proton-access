# TOMDOM CORE — plan wdrożenia

## Etap 1: stabilny rdzeń
- [x] Struktura projektu Python/FastAPI
- [x] Konfiguracja przez zmienne środowiskowe i przykład .env (bez sekretów w Git)
- [x] SQLite i trwały zapis danych
- [ ] Migracje i automatyczne kopie zapasowe
- [ ] Logowanie użytkowników i role (obecnie wspólny token API)
- [ ] Log audytowy zmian
- [x] Podstawowe testy jednostkowe
- [ ] Test uruchomienia na laptopie użytkownika

## Etap 2: TOMDOM LEAD HUNTER
- [x] Model zlecenia: tytuł, opis, lokalizacja, odległość, źródło, URL, termin, kontakt, status
- [x] Twardy limit promienia 20 km egzekwowany przez API dla rekordów z koordynatami
- [x] Deduplikacja po dokładnym URL źródła
- [ ] Deduplikacja po podobieństwie treści
- [x] Data utworzenia i aktualizacji rekordu
- [ ] Automatyczne pobieranie z publicznych źródeł i historia weryfikacji
- [x] Wstępna ocena GO / WARUNKOWE / NO-GO z uzasadnieniem
- [x] Eksport CSV
- [ ] Eksport XLSX

## Etap 3: obsługa firmy
- [ ] CRM kontrahentów i kontaktów
- [ ] Oferty i kosztorysy z VAT
- [ ] Projekty, etapy, harmonogramy i protokoły
- [ ] Pracownicy i przypisania do budów
- [ ] Magazyn, narzędzia i sprzęt
- [ ] Faktury, należności i koszty

## Etap 4: dostęp i utrzymanie
- [x] Responsywny panel WWW w podstawowym zakresie
- [ ] PWA i instalacja na telefonie
- [ ] Dostęp z telefonu w sieci lokalnej
- [ ] Bezpieczny dostęp zdalny
- [ ] Monitoring, logi i kopie zapasowe
- [x] Skrypt uruchomieniowy Windows (lokalny, tylko 127.0.0.1)
- [ ] Instalator i usługa startująca z Windowsem
- [x] Podstawowy workflow CI do testów

## Kryteria odbioru
- [ ] Dane nie znikają po restarcie laptopa i kopie są odtwarzalne.
- [x] API odrzuca zlecenia z koordynatami poza skonfigurowanym promieniem.
- [x] Każde zlecenie ma źródło i link do weryfikacji.
- [x] Duplikaty dokładnego URL są odrzucane.
- [x] Użytkownik widzi uzasadnienie wstępnej oceny.
- [ ] Przywrócenie kopii zapasowej jest przetestowane.

## Status techniczny
Kod MVP zapisano na gałęzi `tomdom-core-bootstrap`. Nie został uruchomiony na laptopie użytkownika. Automatyczne skanowanie BIP/LOKUM, geokodowanie, kopie zapasowe, indywidualne konta i pełne moduły firmowe pozostają do wdrożenia. Współrzędne punktu bazowego Bartoszyc w `.env.example` są przybliżone i wymagają weryfikacji.
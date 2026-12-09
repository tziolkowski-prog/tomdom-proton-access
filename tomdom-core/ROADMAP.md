# TOMDOM CORE — plan wdrożenia

## Etap 1: stabilny rdzeń
- [x] Struktura projektu Python/FastAPI
- [x] Konfiguracja przez zmienne środowiskowe i przykład .env (bez sekretów w Git)
- [x] SQLite i trwały zapis danych
- [ ] Migracje i automatyczne kopie zapasowe
- [ ] Logowanie, role: administrator, biuro, pracownik
- [ ] Log audytowy zmian
- [ ] Testy jednostkowe i test uruchomienia na laptopie

## Etap 2: TOMDOM LEAD HUNTER
- [x] Model zlecenia: tytuł, opis, lokalizacja, odległość, źródło, URL, termin, kontakt, status
- [x] Twardy limit promienia 20 km egzekwowany przez API
- [x] Deduplikacja po dokładnym URL źródła
- [ ] Deduplikacja po podobieństwie treści
- [x] Historia utworzenia i aktualizacji rekordu
- [ ] Automatyczne pobieranie z publicznych źródeł i historia weryfikacji
- [ ] Ocena GO / WARUNKOWE / NO-GO z uzasadnieniem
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
- [ ] Responsywny panel/PWA
- [ ] Dostęp z telefonu w sieci lokalnej
- [ ] Bezpieczny dostęp zdalny po osobnym wdrożeniu
- [ ] Monitoring, logi i kopie zapasowe
- [x] Skrypt uruchomieniowy Windows (lokalny, tylko 127.0.0.1)
- [ ] Instalator i usługa startująca z Windowsem

## Kryteria odbioru
- Dane nie znikają po restarcie laptopa.
- Zlecenia spoza promienia 20 km nie trafiają do aktywnej listy.
- Każde zlecenie ma źródło i link do weryfikacji.
- Duplikaty są łączone, a nie mnożone.
- Użytkownik widzi, dlaczego lead otrzymał daną ocenę.
- Przywrócenie kopii zapasowej jest przetestowane.

## Status techniczny
MVP API i schemat bazy są zapisane w repozytorium. Nie zostały jeszcze uruchomione ani przetestowane na laptopie użytkownika. Automatyczne pobieranie ogłoszeń, uwierzytelnianie i interfejs nie są jeszcze wdrożone.

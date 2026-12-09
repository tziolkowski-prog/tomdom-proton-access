# TOMDOM CORE — plan wdrożenia

## Etap 1: stabilny rdzeń
- [ ] Struktura projektu Python/FastAPI
- [ ] Konfiguracja przez plik .env (bez sekretów w Git)
- [ ] SQLite, migracje i kopie zapasowe
- [ ] Logowanie, role: administrator, biuro, pracownik
- [ ] Log audytowy zmian
- [ ] Testy jednostkowe i test uruchomienia

## Etap 2: TOMDOM LEAD HUNTER
- [ ] Model zlecenia: tytuł, opis, lokalizacja, odległość, źródło, URL, termin, kontakt, status
- [ ] Twardy filtr Bartoszyce + 20 km
- [ ] Deduplikacja po URL i podobieństwie treści
- [ ] Historia wykrycia i ostatniej weryfikacji
- [ ] Ocena GO / WARUNKOWE / NO-GO z uzasadnieniem
- [ ] Eksport CSV/XLSX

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
- [ ] Instalator i usługa startująca z Windowsem

## Kryteria odbioru
- Dane nie znikają po restarcie laptopa.
- Zlecenia spoza promienia 20 km nie trafiają do aktywnej listy.
- Każde zlecenie ma źródło i link do weryfikacji.
- Duplikaty są łączone, a nie mnożone.
- Użytkownik widzi, dlaczego lead otrzymał daną ocenę.
- Przywrócenie kopii zapasowej jest przetestowane.

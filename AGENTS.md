# Instrukcje dla agentów: Zwierzoszachy

## Każda zmiana
- Zacznij od źródła. Ustal wszystkie materiały, na które wpływa zmiana: grafiki SVG/PNG i ich ZIP-y, obie warstwy instrukcji (tekst i schematy), plansze i pionki PDF, projekty 3MF i STL, miniatury, podglądy 3D, README oraz dokumentację budowania. Przebuduj wszystkie dotknięte pliki, nie nadpisuj bez powodu pozostałych.
- Używaj wspólnych grafik we wszystkich materiałach. Sprawdź zgodność nazw, zasad, kropek ruchu, orientacji pionków i kolorów startowych w każdej zmienionej wersji; schemat ustawienia pokazuje rzeczywistą planszę z czytelnymi polami.
- Zatwierdzaj razem źródła i pliki wynikowe. Sprawdź, czy linki pobierania prowadzą bezpośrednio do właściwych plików, miniatury pokazują bieżącą wersję, a podglądy 3D wczytują właściwy surowy model. Zaktualizuj także linki pinowane do starszych commitów.

## Nowy wariant
- Dostarcz kompletny zestaw jak w pozostałych wersjach: ilustrowana instrukcja PDF, plansza A4 PDF, papierowe pionki do wycięcia i kolorowania A4 PDF oraz kompletny zestaw pionków 3D (edytowalne 3MF jedno- i dwukolorowe bez G-code’u oraz STL).
- Dodaj rozdzielne grafiki pionków (SVG/PNG), miniatury PDF i samego widoku 3D, interaktywny podgląd obrotu oraz kolumnę z kompletem linków w tabeli README.
- Zachowaj zasady Zwierzoszachów: plansza 3 × 4, osiem pionków, dwustronny pionek promocji. Zachowaj też parametry wydruku istniejących zestawów, o ile zadanie ich nie zmienia. Na papierze zostaw puste kropki ruchu do pokolorowania.
- Dodaj wariant do generatorów, nie tylko gotowe pliki. Wykonaj odpowiednie kroki opisane w [dokumentacji budowania](docs/BUDOWANIE.md), otwórz wyrenderowane instrukcje i sprawdź ustawienie obu graczy. Sprawdź geometrię, liczbę pionków, brak G-code’u w plikach źródłowych i dopasowanie na jednym stole Bambu Lab A1. Nie uruchamiaj fizycznego druku.

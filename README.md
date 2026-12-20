# Zwierzoszachy

Dwa warianty gry dla dwóch osób na planszy 3 × 4: **Łap Lwa** i **Łap Mikołaja**.

| Wariant | Instrukcja | Plansza A4 | Pionki do pokolorowania | Grafiki SVG i PNG | Projekt 3MF |
| --- | --- | --- | --- | --- | --- |
| **Łap Lwa** | [PDF](print/Lap-Lwa/instrukcja-A4.pdf) | [PDF](print/Lap-Lwa/plansza-A4.pdf) | [PDF](print/Lap-Lwa/kolorowanka-A4.pdf) | [Pliki](art/Lap-Lwa) | [1 kolor](models/Lap-Lwa/Pionki-A1.3mf) · [2 kolory](models/Lap-Lwa/Pionki-A1-2-kolory.3mf) |
| **Łap Mikołaja** | [PDF](print/Lap-Mikolaja/instrukcja-A4.pdf) | [PDF](print/Lap-Mikolaja/plansza-A4.pdf) | [PDF](print/Lap-Mikolaja/kolorowanka-A4.pdf) | [Pliki](art/Lap-Mikolaja) | [1 kolor](models/Lap-Mikolaja/Pionki-A1.3mf) · [2 kolory](models/Lap-Mikolaja/Pionki-A1-2-kolory.3mf) |

![Oba zestawy pionków](art/podglad.png)

- **Papier:** drukuj w skali 100%, bez dopasowania. Pole ma 48 × 48 mm, a pionek 40 × 40 mm. Po wycięciu przyklej kurę z tyłu kurczaka albo gwiazdkę z tyłu prezentu.
- **Druk 3D:** edytowalne projekty 3MF **nie zawierają G-code’u**. Otwórz projekt w Bambu Studio i potnij płytę. Każdy projekt zawiera 8 pionków 40 × 40 × 15 mm. Profil: A1 0,4 mm, PETG HF, Textured PEI, warstwa 0,28 mm, po 2 warstwy góra/dół, bez podpór. W folderach `models/` są też poszczególne STL-e. Kropki na modelach są zagłębione, do wypełnienia kolorem.

- **Dwa kolory:** projekt ma dwa materiały PETG HF: jasny korpus oraz czerwony wzór postaci razem z kropkami. Promocja ma czerwony dwustronny wzór. Do automatycznej zmiany filamentu użyj AMS lite i sprawdź przypisanie obu kolorów przed cięciem. Jeśli drukujesz bez AMS lite, wybierz projekt jednokolorowy.

## Odtworzenie PDF-ów

Na Linuksie potrzebne są: Python 3.11+, Inkscape CLI, fonty DejaVu, Poppler i Make. Jednorazowo zainstaluj zależności:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Potem uruchom **`make pdf`**. Sześć plików A4 pojawi się w `build/deliver/`; pliki do pobrania w `print/` nie zostaną nadpisane.

1. [`src/artwork.py`](src/artwork.py) i [`src/holiday_art.py`](src/holiday_art.py) zawierają rysunki postaci, kolory oraz pozycje kropek ruchu. Powstają osobne SVG/PNG i dwa arkusze SVG do pokolorowania.
2. [`src/layout/`](src/layout) zawiera układy instrukcji i plansz. [`src/documents.py`](src/documents.py) składa obie instrukcje i planszę zwierzęcą w ReportLab z tych samych obrazków pionków. Świąteczna plansza i kolorowanki przechodzą z SVG do PDF przez Inkscape.
3. [`tools/build-pdfs.sh`](tools/build-pdfs.sh) uruchamia całość i sprawdza format oraz liczbę stron.

## Odtworzenie modeli

Zainstaluj dodatkowo OpenSCAD i uruchom **`make models`**. SVG grawerunku jest przetwarzany na kontury, z których OpenSCAD wycina oznaczenia w pionkach. Skrypt sprawdza zagłębienia w miejscach kropek na obu stronach dwustronnych pionków. [`tools/pack-3mf.py`](tools/pack-3mf.py) pakuje modele i ustawienia na jedną płytę, bez cięcia i bez dołączania G-code’u.

Zasady oparto na Dōbutsu Shōgi, grze Madoki Kitao zilustrowanej przez Maiko Fujitę. Ilustracje i modele w repozytorium opracowano osobno. [Instrukcja polskiego wydawcy „Złapmy lwa!”](https://www.zlapmylwa.pl/wp-content/uploads/2018/04/zlapmy_lwa_instrukcja-2.pdf)

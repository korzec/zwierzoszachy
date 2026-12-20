# Jak działa repozytorium

Polecenia uruchamiaj z katalogu głównego repozytorium.

## Odtworzenie PDF-ów

Na Linuksie potrzebne są: Python 3.11+, Inkscape CLI, fonty DejaVu, Poppler i Make. Jednorazowo zainstaluj zależności:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Potem uruchom **`make pdf`**. Sześć plików A4 pojawi się w `build/deliver/`; pliki do pobrania w `print/` nie zostaną nadpisane.

1. [`src/artwork.py`](../src/artwork.py) i [`src/holiday_art.py`](../src/holiday_art.py) zawierają rysunki postaci, kolory oraz pozycje kropek ruchu. Powstają osobne SVG/PNG i dwa arkusze SVG do pokolorowania.
2. [`src/layout/`](../src/layout) zawiera układy instrukcji i plansz. [`src/documents.py`](../src/documents.py) składa w ReportLab obie instrukcje z grafik pionków i planszę zwierzęcą z samych ilustracji postaci. Świąteczna plansza i kolorowanki przechodzą z SVG do PDF przez Inkscape.
3. [`tools/build-pdfs.sh`](../tools/build-pdfs.sh) uruchamia całość i sprawdza format oraz liczbę stron.

## Odtworzenie modeli

Zainstaluj dodatkowo OpenSCAD i uruchom **`make models`**. SVG grawerunku jest przetwarzany na kontury, z których OpenSCAD wycina oznaczenia w pionkach. Skrypt sprawdza zagłębienia w miejscach kropek na obu stronach dwustronnych pionków. [`tools/pack-3mf.py`](../tools/pack-3mf.py) pakuje modele i ustawienia na jedną płytę, bez cięcia i bez dołączania G-code’u.

## Ustawienia druku 3D

- **Druk 3D:** edytowalne projekty 3MF **nie zawierają G-code’u**. Otwórz projekt w Bambu Studio i potnij płytę. Każdy projekt zawiera 8 pionków 40 × 40 × 15 mm. Profil: A1 0,4 mm, PETG HF, Textured PEI, warstwa 0,28 mm, po 2 warstwy góra/dół, bez podpór. W folderach `models/` są też poszczególne STL-e. Kropki na modelach są zagłębione, do wypełnienia kolorem.

- **Dwa kolory:** projekt ma dwa materiały PETG HF: jasny korpus oraz czerwony wzór postaci razem z kropkami. Promocja ma czerwony dwustronny wzór. Do automatycznej zmiany filamentu użyj AMS lite i sprawdź przypisanie obu kolorów przed cięciem. Jeśli drukujesz bez AMS lite, otwórz plik `Pionki-A1.3mf` w folderze wybranego wariantu w `models/`.

## Miniatury w README

Uruchom `python3 tools/build-previews.py`, aby odświeżyć miniatury w `docs/previews/` po podmianie plików w `print/` lub `models/`. PDF-y renderuje Poppler, a widok płyty 3MF powstaje z geometrii modeli i przypisań kolorów. Skrypt nie tnie modeli ani nie zmienia plików do druku.

[Instrukcja polskiego wydawcy „Złapmy lwa!”](https://www.zlapmylwa.pl/wp-content/uploads/2018/04/zlapmy_lwa_instrukcja-2.pdf)

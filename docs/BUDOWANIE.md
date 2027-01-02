# Jak działa repozytorium

Polecenia uruchamiaj z katalogu głównego repozytorium.

## Odtworzenie PDF-ów

Na Linuksie potrzebne są: Python 3.11+, Inkscape CLI, fonty DejaVu, Poppler i Make. Jednorazowo zainstaluj zależności:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Potem uruchom **`make pdf`**. Dla każdej wersji powstaną trzy pliki A4 w `build/deliver/`; pliki do pobrania w `print/` nie zostaną nadpisane. Powstaną też dwa wspólne arkusze A4: siatka pudełka `Zwierzoszachy-pudelko-A4.pdf` i składana plansza `Zwierzoszachy-plansza-do-pudelka-A4.pdf`.

1. [`src/artwork.py`](../src/artwork.py) łączy rysunki postaci z kolorami i kropkami ruchu. Powstają osobne SVG/PNG, ich ZIP-y oraz arkusze do kolorowania. Motywy świąteczne i kosmiczne są w [`src/holiday_art.py`](../src/holiday_art.py) i [`src/solar_art.py`](../src/solar_art.py).
2. [`src/layout/`](../src/layout) zawiera układy instrukcji i plansz. [`src/documents.py`](../src/documents.py) składa instrukcje i plansze dla Łap Lwa i Układu Słonecznego w ReportLab. Świąteczna plansza i kolorowanki przechodzą z SVG do PDF przez Inkscape.
3. [`tools/build-pdfs.sh`](../tools/build-pdfs.sh) uruchamia całość i sprawdza format oraz liczbę stron.

Źródłem papierowego pudełka jest [`src/paper_box.py`](../src/paper_box.py). Po sprawdzeniu przenieś wynik do `print/Pudelko/pudelko-A4.pdf`. Planszę generuje [`src/pocket_board.py`](../src/pocket_board.py); opublikuj ją jako `print/Pudelko/plansza-do-pudelka-A4.pdf`. Wszystkie trzy tematyczne plansze oraz plansza wspólna wykorzystują pola 43 mm i po wycięciu mają 129 × 172 mm; wspólna geometria: [src/board_geometry.py](../src/board_geometry.py). Przy zmianie pudełka sprawdź, czy plansza 129 × 86 mm po jednym złożeniu nadal mieści się razem z ośmioma pionkami 40 × 40 × 15 mm. Podgląd składanego modelu 3D używa wymiarów montażowych z `Plansza.scad`; przy zmianie zawiasu lub wymiarów sprawdź ustawienia montażu w `docs/podglad-3d/pudelko.html` i `viewer.js`, a następnie odśwież miniaturę.

## Odtworzenie modeli

Zainstaluj dodatkowo OpenSCAD i uruchom **`make models`**. SVG grawerunku jest przetwarzany na kontury, z których OpenSCAD wycina oznaczenia w pionkach. Skrypt sprawdza zagłębienia w miejscach kropek na obu stronach dwustronnych pionków. [`tools/pack-3mf.py`](../tools/pack-3mf.py) pakuje modele i ustawienia na jedną płytę, bez cięcia i bez dołączania G-code’u.

## Ustawienia druku 3D

- **Druk 3D:** edytowalne projekty 3MF **nie zawierają G-code’u**. Otwórz projekt w Bambu Studio i potnij płytę. Każdy projekt zawiera 8 pionków 40 × 40 × 15 mm. Profil: A1 0,4 mm, PETG HF, Textured PEI, warstwa 0,28 mm, po 2 warstwy góra/dół, bez podpór. W folderach `models/` są też poszczególne STL-e. Kropki na modelach są zagłębione, do wypełnienia kolorem.

- **Dwa kolory:** projekt ma dwa materiały PETG HF: jasny korpus oraz czerwony wzór postaci razem z kropkami. Promocja ma czerwony dwustronny wzór. Do automatycznej zmiany filamentu użyj AMS lite i sprawdź przypisanie obu kolorów przed cięciem. Jeśli drukujesz bez AMS lite, otwórz plik `Pionki-A1.3mf` w folderze wybranego wariantu w `models/`.

## Publikacja wariantu

Przenieś sprawdzone PDF-y z `build/deliver/` do `print/<wariant>/`, grafiki z `build/assets/<wariant>/` wraz z ZIP-em do `art/<wariant>/`, a 3MF-y i STL-e do `models/<wariant>/`. Opublikuj też odpowiednie źródła. Nie dodawaj pociętych projektów ani G-code’u.

Podgląd 3D jest w [`docs/podglad-3d/`](podglad-3d). Wszystkie wersje używają tego samego skryptu; strona wariantu wskazuje jego surowy plik 3MF. Dodaj do tabeli README link do strony podglądu oraz osobne linki pobierania PDF i 3MF.

## Miniatury w README

Uruchom `python3 tools/build-previews.py`, aby odświeżyć miniatury w `docs/previews/` po podmianie plików w `print/` lub `models/`. PDF-y renderuje Poppler, a widok płyty 3MF powstaje z geometrii modeli i przypisań kolorów. Skrypt nie tnie modeli ani nie zmienia plików do druku.

[Instrukcja polskiego wydawcy „Złapmy lwa!”](https://www.zlapmylwa.pl/wp-content/uploads/2018/04/zlapmy_lwa_instrukcja-2.pdf)

## Wersja 9 × 9 (pełne shōgi)

`make shogi9` tworzy plansze 4 × A4 i 5 × A4 (387 × 387 mm, pola 43 mm); druga składa się z dziewięciu sekcji 129 × 129 mm i ma schemat montażu na ostatniej stronie, instrukcję 2 × A4, dwustronne papierowe pionki w dwóch wersjach (kolorowej z żółtą gwiazdką promocji i kolorowance, po 4 × A4, 40 mm) i oddzielne grafiki SVG/PNG. `make shogi9-models` generuje dodatkowo STL-e i oba edytowalne projekty 3MF z 20 pionkami na płycie A1; wydrukuj tę płytę dwa razy. Zestaw 40 pionków nie mieści się na jednej płycie. Generator: [`src/shogi9.py`](../src/shogi9.py), korzysta z istniejących ilustracji, profili druku i generatora fazowanych pionków. Wyniki w `build/shogi9/print`, `build/shogi9/art` i `build/shogi9/models` publikuj do odpowiednich folderów `Lap-Lwa-9x9`; miniatury odtwarza `tools/build-previews.py`. Dla planszy sekcyjnej sprawdź dziewięć kwadratów po 129 mm, 5 stron A4, trzy rzędy kolorów i zgodność z pudełkiem 2 × A4. Generator tworzy także `plansza-5xA4-5proc.pdf`: identyczne wymiary, 5% sumarycznego wypełnienia CMYK na polach i ciemna siatka. Nie nadpisuj mniejszych wersji.

### Pudełko 9 × 9

`make shogi9-box` generuje [PDF 3 × A4](../print/Lap-Lwa-9x9/pudelko-3xA4.pdf), dno i wieczko STL/3MF oraz miniatury. Źródła: [`src/paper_box9.py`](../src/paper_box9.py) i [`models/Pudelko-9x9`](../models/Pudelko-9x9). Wymagane dodatkowo Pillow i NumPy. Sprawdź składanie planszy 193,5 × 193,5 mm, pojemność 40 pionków w dwóch warstwach, skalę 50 mm PDF i dwie płyty A1. Nie nadpisuj pudełka 3 × 4.

Kompaktowe pudełko na dwie kartki A4: [`src/paper_box9_compact.py`](../src/paper_box9_compact.py), [PDF 2 × A4](../print/Lap-Lwa-9x9/pudelko-2xA4.pdf). Dno 132 × 202 × 34 mm, wieczko 135 × 205 × 34 mm. Oba wykroje mieszczą się na A4: odpowiednio 200 × 270 mm i 203 × 273 mm. Wszystkie cztery ilustrowane ścianki są połączone z wieczkiem, a zasady znajdują się na dnie. Dwa jednoczęściowe wykroje z zakładkami. Pionki ustawione na krawędzi (8 × 15 mm oraz 5 × 40 mm), plansza złożona do 96,75 × 193,5 mm lub w trzecie części do 129 × 129 mm; pasuje również plansza 3 × 4 (129 × 86 mm po złożeniu). Wieczko nasuwa się na dno i obejmuje wystające pionki z planszą; obie części mają ścianki tej samej wysokości. Generuje je również `make shogi9-box`.

Oba papierowe pudełka 9×9 korzystają ze wspólnych ilustracji i układu [`src/paper_box9_common.py`](../src/paper_box9_common.py): osiem podstawowych pionków na wieczku, po dwa same zwierzęta na każdej bocznej ściance, skrót zasad oraz ustawienie startowe na dnie. Cięcie: linia ciągła 1 pt; zgięcia: ciągłe kreski 0,18 pt tylko na końcach (4 mm). Wariant 2 × A4 ma ścianki dna i wieczka wysokości 34 mm.

Kolory rzędów startowych (zielony i niebieski) są wspólne dla planszy 9×9, instrukcji oraz układu na spodzie obu pudełek. Na dwóch ściankach pudełka umieszczono także czas 30–60 min i link do repozytorium, jak w małej wersji.

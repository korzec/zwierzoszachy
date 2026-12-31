# Pudełko do Łap Lwa 9 × 9

![Dno i wieczko](../../docs/previews/9x9-pudelko-3mf.png)

- **Pojemność:** 40 pionków 40 × 40 × 15 mm, 5 × 4 w dwóch warstwach; po ułożeniu połóż na nich planszę papierową złożoną dwukrotnie wzdłuż szwów (193,5 × 193,5 mm). Wąska przegródka mieści np. taśmę lub złożoną instrukcję.
- **Dno:** 208,6 × 200,6 × 37,6 mm; wnętrze 205 × 197 × 36 mm. Pole na pionki 205 × 164 mm. Wieczko nasuwane z 0,45 mm luzu na stronę; dwa wybrania do uchwycenia. Wymiary zamkniętego pudełka ok. 213,1 × 205,1 × 39,2 mm.
- **Druk:** [dno 3MF](https://raw.githubusercontent.com/korzec/zwierzoszachy/main/models/Pudelko-9x9/Pudelko-A1.3mf) i [wieczko 3MF](https://raw.githubusercontent.com/korzec/zwierzoszachy/main/models/Pudelko-9x9/Wieczko-A1.3mf). Osobne płyty Bambu Lab A1 256 × 256 mm, bez G-code’u. Alternatywnie [dno STL](Pudelko.stl), [wieczko STL](Wieczko.stl).
- W Bambu Studio wybierz A1 0,4 mm, PETG HF, 0,20 mm, 4 obrysy, 4 warstwy górne i dolne, bez podpór. Wieczko drukuj w orientacji zapisanej w pliku (napisem do stołu). Zwykłe 3MF zawierają siatki, nie profil filamentu. Zachowaj skalę 100%.
- Geometrycznie sprawdzono wymiary i szczelność obu siatek, nie drukowano fizycznie. Przed pełnym wydrukiem sprawdź wymiar rzeczywistych pionków i planszy; dopasowanie pokrywy zależy od tolerancji drukarki. Wieczko nie ma zatrzasku — do transportu można zabezpieczyć gumką.

## Wersja papierowa

**[Kompaktowy PDF na 2 A4](https://raw.githubusercontent.com/korzec/zwierzoszachy/main/print/Lap-Lwa-9x9/pudelko-2xA4.pdf)** ([podgląd](../../docs/previews/9x9-pudelko-2xA4.png)). Płytkie dno 132 × 202 × 21 mm między liniami zagięcia, głębokie ilustrowane wieczko 135 × 205 × 34 mm. Tylko dwa wykroje, każdy z czterema integralnymi zakładkami do sklejenia. Ustaw 40 pionków pionowo w układzie 8 × 5 (120 × 200 × 40 mm); planszę złóż do 96,75 × 193,5 mm lub w trzecie części do 129 × 129 mm i połóż na wierzchu. Pasuje także plansza 3 × 4 po złożeniu do 129 × 86 mm. Nasuń głębokie wieczko na płytkie dno. Zakładka bocznych ścianek pozwala zamknąć zestaw także przy kilku milimetrach grubości planszy. Wydrukuj 100%, sprawdź linię kontrolną i marginesy drukarki (3,5 mm po bokach). Przymierz przed sklejeniem; wzmocnij płaskie powierzchnie tekturą od zewnątrz, zabezpiecz gumką.


[PDF na 3 A4](https://raw.githubusercontent.com/korzec/zwierzoszachy/main/print/Lap-Lwa-9x9/pudelko-3xA4.pdf). Wewnętrzne wymiary między liniami zagięcia: 197 × 205 × 36 mm; wieczko 200 × 208 × 16 mm. Drukuj 100%, sprawdź linię 50 mm na trzeciej stronie. Wzmocnij dno i wieczko tekturą; do ścianek użyj kartonu ok. 200–300 g/m². Dopasuj pokrywę przed sklejeniem bocznych ścianek, szczególnie jeśli używasz grubej tektury.

## Odtwarzanie

`make shogi9-box` – OpenSCAD, Python, ReportLab, Poppler, Pillow i NumPy.

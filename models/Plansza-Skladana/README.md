# Zwierzoszachy: składana plansza–pudełko

[Plik 3MF do druku 3D](https://raw.githubusercontent.com/korzec/zwierzoszachy/main/models/Plansza-Skladana/Zwierzoszachy-Plansza-Pudelko-bez-srub.3mf)

- Wspólny model dla wszystkich wariantów. Plansza 3 × 4, nominalnie 141 × 188 mm (pola 47 mm). Po złożeniu ma ok. 141 × 94 × 32,5 mm bez okucia.
- Płyta planszy ma 0,60 mm (trzy warstwy po 0,20 mm), z kratkami z drugiego filamentu tylko na pierwszej warstwie, bez klejenia i naklejek.
- Osiem kieszeni na pionki 40 × 40 × 15 mm. Boczne sprężyste wypustki dociskają pionki; wycięcia między nimi ułatwiają chwyt.
- Zawias ma więcej luzu na osi i między uszami oraz wybrania na okucie. Zamknięcie to jeden zatrzask na obudowie, bez zdejmowanej zasuwki.

## Druk i montaż

1. Otwórz 3MF jako projekt w Bambu Studio. Na jednej płycie A1 są obie połówki, dwa sworznie i dwa klipsy osi. Zostaw powierzchnię planszy skierowaną w dół. Profil: dysza 0,4 mm, Bambu PETG HF, Textured PEI, warstwa 0,20 mm; kolor 2 to kratki. Plik jest edytowalny i nie zawiera G-code’u.
2. Ułóż połówki kieszeniami do góry i zazęb ucha. Wsuń sworznie od brzegów planszy, po jednym z lewej i prawej. Na końcu każdego sworznia nasuń klips z boku na rowek. Klipsy zostają na zawiasach podczas otwierania.
3. Wciśnij pionek na płasko. Jeśli któryś wchodzi zbyt ciasno, sprawdź jego wymiar i usuń zadziory zamiast wciskać na siłę. Aby otworzyć pudełko, odciągnij wypustkę na środku przedniej krawędzi i rozchyl połówki. Do gry rozłóż planszę i odwróć kratkami do góry.

Spasowanie nowej wersji sprawdzono w modelu, nie na wydrukowanym egzemplarzu. W szczególności siła zatrzasku i chwyt kieszeni zależą od filamentu i tolerancji drukarki.

Źródła: `Plansza.scad`, `profil-A1-PETG-HF.json` i `pack.py`. Polecenie `bash build-models.sh` odtwarza STL-e i 3MF (OpenSCAD i Python 3).

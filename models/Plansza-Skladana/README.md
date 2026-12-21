# Zwierzoszachy: składana plansza–pudełko

- Wspólny model dla „Łap Lwa” i „Łap Mikołaja”. Plansza 3 × 4, nominalnie 144 × 192 mm i pola 48 mm. Składa się między środkowymi rzędami.
- Po złożeniu korpus ok. 144 × 96 × 36 mm (bez wystających zawiasów i zasuwki). W środku 8 kieszeni na pionki 40 × 40 × 15 mm.
- Dno ma 0,4 mm poza żebrami i mocowaniami. Ścianki 1,6 mm. Kratki z drugiego filamentu są zlicowane z powierzchnią planszy.

[Plik 3MF do druku 3D](Zwierzoszachy-Plansza-Pudelko-bez-srub.3mf)

## Druk i montaż

1. Otwórz plik 3MF jako projekt w Bambu Studio. Obie połówki, zasuwka, dwa sworznie i dwa klipsy są ułożone na jednej płycie A1. Zostaw powierzchnię planszy skierowaną w dół. Projekt: dysza 0,4 mm, Bambu PETG HF, Textured PEI, warstwa 0,20 mm. Ustaw dwa kolory tego samego materiału; kolor 2 to kratki. Plik nie zawiera pociętego G-code'u.
2. Po odklejeniu wydruków z płyty ułóż połówki otworami do góry i zazęb ucha zawiasów. Wsuń wydrukowane sworznie od brzegów planszy, po jednym z lewej i prawej. Na końcu każdego sworznia, od strony środka planszy, nasuń klips z boku na rowek (nie wciskaj klipsa przez końcówkę). Śruby, nakrętki i klej nie są potrzebne.
3. Zamknij i wsuń drukowaną zasuwkę z boku na obie przednie listwy. Do gry wyjmij pionki i odwróć rozłożoną planszę kratkami do góry. Bez papieru i bez kleju.
4. Najpierw przymierz zamknięcie i zawiasy na wydruku. Nie wciskaj sworzni na siłę. Jeśli otwór jest ciasny, najpierw usuń zadziory ze sworznia i z otworu. Klipsy to małe, zdejmowane części. Spasowanie nie było sprawdzane na wydrukowanym egzemplarzu.

Źródła: Plansza.scad + profil-A1-PETG-HF.json + pack.py. Aby odtworzyć STL-e i 3MF, uruchom `bash build-models.sh` (OpenSCAD i Python 3).

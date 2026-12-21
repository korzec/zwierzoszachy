"""One-sheet A4 tuck-top storage box for eight 40 × 40 × 15 mm pieces."""
import argparse
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS = Path("/usr/share/fonts/truetype/dejavu")
CUT, FOLD, INK = "#253533", "#47616a", "#243a33"
BASE, WALL, LID, FLAP = "#f3f6f2", "#e7f0e9", "#edf3ee", "#dce9df"

# All coordinates are millimetres from the top left of A4.
OUTLINE = [(67,10),(143,10),(146.5,15),(146.5,27),
           (158.5,32),(158.5,104),(146.5,110),
           (146.5,143),(155.5,126),(177.5,126),(179.5,143),
           (179.5,226),(177.5,243),(155.5,243),(146.5,226),
           (146.5,259),(63.5,259),
           (63.5,226),(54.5,243),(32.5,243),(30.5,226),
           (30.5,143),(32.5,126),(54.5,126),(63.5,143),
           (63.5,110),(51.5,104),(51.5,32),(63.5,27),
           (63.5,15)]
CREASES = [
    (63.5,27,146.5,27), (63.5,110,146.5,110),
    (63.5,143,146.5,143), (63.5,226,146.5,226),
    (63.5,27,63.5,110), (146.5,27,146.5,110),
    (63.5,143,63.5,226), (146.5,143,146.5,226),
    (30.5,143,63.5,143), (146.5,143,179.5,143),
    (30.5,226,63.5,226), (146.5,226,179.5,226),
]
TABS = [((30.5,143),(63.5,143),(54.5,126),(32.5,126)),
        ((146.5,143),(179.5,143),(177.5,126),(155.5,126)),
        ((30.5,226),(63.5,226),(54.5,243),(32.5,243)),
        ((146.5,226),(179.5,226),(177.5,243),(155.5,243))]


def generate(path):
    pdfmetrics.registerFont(TTFont("Body", str(FONTS / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("Bold", str(FONTS / "DejaVuSans-Bold.ttf")))
    c = canvas.Canvas(str(path), pagesize=A4, invariant=True, pageCompression=True)
    c.setTitle("Zwierzoszachy: pudełko na pionki A4")
    c.setAuthor("Zwierzoszachy")

    def height(y):
        return A4[1] - y * mm

    def pt(x, y):
        return x * mm, height(y)

    def label(x, y, value, size=9, bold=False, align="center", color=INK):
        c.setFillColor(HexColor(color))
        c.setFont("Bold" if bold else "Body", size)
        (c.drawCentredString if align == "center" else c.drawString)(*pt(x, y), value)

    def polygon(points, color=None):
        p = c.beginPath()
        p.moveTo(*pt(*points[0]))
        for point in points[1:]:
            p.lineTo(*pt(*point))
        p.close()
        if color:
            c.setFillColor(HexColor(color))
        c.drawPath(p, fill=bool(color), stroke=not color)

    def rect(x, y, w, h, color):
        c.setFillColor(HexColor(color))
        c.rect(x * mm, height(y + h), w * mm, h * mm, fill=1, stroke=0)

    def line(x1, y1, x2, y2):
        c.line(*pt(x1, y1), *pt(x2, y2))

    polygon(OUTLINE, WALL)
    rect(63.5, 27, 83, 83, LID)
    rect(63.5, 143, 83, 83, BASE)
    for tab in TABS:
        polygon(tab, FLAP)
    c.setStrokeColor(HexColor(CUT))
    c.setLineWidth(.9)
    polygon(OUTLINE)
    c.setStrokeColor(HexColor(FOLD))
    c.setLineWidth(.65)
    c.setDash(2.4, 2.2)
    for crease in CREASES:
        line(*crease)
    c.setDash()

    # Lock tab and four illustrated squares on the outward-facing lid.
    label(105, 21, "WSUŃ DO ŚRODKA", 6.7, True, color=FOLD)
    for x in (94, 106):
        for y in (45, 57):
            c.setFillColor(HexColor("#335958" if x == 94 else "#729481"))
            c.roundRect(x * mm, height(y + 9), 9 * mm, 9 * mm, 1.75 * mm, fill=1, stroke=0)
            c.setFillColor(HexColor("#f8f6e8"))
            c.circle((x + 4.5) * mm, height(y + 4.5), 1 * mm, fill=1, stroke=0)
    label(105, 80, "Zwierzoszachy", 20, True)
    label(105, 88, "PUDEŁKO NA PIONKI", 8.5, True, color=FOLD)
    label(105, 96, "Łap Lwa  ·  Łap Mikołaja  ·  Układ Słoneczny", 7.5)
    for x in (45.5, 164.5):
        for y in (136, 236.5):
            label(x, y, "KLEJ", 7, True, color=FOLD)

    label(105, 247, "ZWIERZOSZACHY", 9, True)
    label(105, 269, "1. Wytnij po ciągłej linii.  2. Zagnij po przerywanej.", 8.4)
    label(105, 275, "3. Przyklej cztery zakładki od środka do przedniej i tylnej ścianki.", 8.4)
    label(105, 281, "4. Zagnij boczne klapki wieczka do środka i wsuń górny języczek.", 8.4)
    label(105, 287, "A4, skala 100% · papier 160–220 g/m² · 83 × 83 × 33 mm", 7.6, color=FOLD)
    c.showPage()
    c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    generate(args.output)

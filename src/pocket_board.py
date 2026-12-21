"""Generate the A4 fold-up board that fits the shared paper box."""
import argparse
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from paper_box import FONTS

CELL = 48
BOX_INSIDE = 83
FOLDED = (3 * CELL / 2, CELL)
INK, GUIDE = "#253533", "#566a70"
ROWS = ("#d5e7f5", "#f7f5ec", "#f7f5ec", "#dcebd7")


def generate(path):
    assert CELL > 40 and max(FOLDED) + 2 < BOX_INSIDE
    pdfmetrics.registerFont(TTFont("Body", str(FONTS / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("Bold", str(FONTS / "DejaVuSans-Bold.ttf")))
    c = canvas.Canvas(str(path), pagesize=A4, invariant=True, pageCompression=True)
    c.setTitle("Zwierzoszachy: składana plansza do papierowego pudełka")
    c.setAuthor("Zwierzoszachy")

    def pt(x, y):
        return x * mm, A4[1] - y * mm

    def label(x, y, value, size=9, bold=False, color=INK):
        c.setFillColor(HexColor(color))
        c.setFont("Bold" if bold else "Body", size)
        c.drawString(*pt(x, y), value)

    def rect(x, y, w, h, color=None):
        if color:
            c.setFillColor(HexColor(color))
        c.rect(*pt(x, y + h), w * mm, h * mm, fill=bool(color), stroke=not color)

    def line(x1, y1, x2, y2):
        c.line(*pt(x1, y1), *pt(x2, y2))

    label(33, 17, "Zwierzoszachy", 21, True)
    label(33, 24, "SKŁADANA PLANSZA DO PAPIEROWEGO PUDEŁKA", 8.6, True, GUIDE)

    x, y = 33, 35
    w, h = 3 * CELL, 4 * CELL
    for row, color in enumerate(ROWS):
        rect(x, y + row * CELL, w, CELL, color)

    c.setStrokeColor(HexColor(INK))
    c.setLineWidth(1)
    for col in (1, 2):
        line(x + col * CELL, y, x + col * CELL, y + h)
    for row in (1, 2, 3):
        line(x, y + row * CELL, x + w, y + row * CELL)
    c.setLineWidth(1.7)
    rect(x, y, w, h)

    # Keep the playable grid clean. Fold markers are outside the cut line.
    c.setStrokeColor(HexColor(GUIDE))
    c.setLineWidth(.9)
    c.setDash(2.4, 2)
    for row in (1, 2, 3):
        yy = y + row * CELL
        line(x - 6, yy, x - 1, yy)
        line(x + w + 1, yy, x + w + 6, yy)
    line(x + w / 2, y - 6, x + w / 2, y - 1)
    line(x + w / 2, y + h + 1, x + w / 2, y + h + 6)
    c.setDash()

    label(33, 244, "1. Wytnij po grubej ramce.", 9)
    label(33, 250, "2. Złóż cztery rzędy w harmonijkę wzdłuż linii kratek.", 9)
    label(33, 256, "3. Złóż pasek na pół, tak aby krótsze brzegi się zeszły.", 9)
    label(33, 262, "4. Włóż planszę pod pionki lub połóż na nich.", 9)
    label(33, 273, "144 × 192 mm po wycięciu  •  72 × 48 mm po złożeniu", 8.7, True, GUIDE)
    label(33, 280, "A4, skala 100%  •  zwykły papier 80–100 g/m²", 8.4, color=GUIDE)
    c.showPage()
    c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    generate(args.output)

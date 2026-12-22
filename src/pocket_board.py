"""Generate the A4 fold-up board that fits the shared paper box."""
import argparse
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from board_colors import ROW_FILLS
from paper_box import BOX_DEPTH, BOX_LENGTH, BOX_WIDTH, FONTS

CELL = 43
PIECE = 40
FOLDED = (3 * CELL, 2 * CELL)
INK, GUIDE = "#253533", "#566a70"
ROWS = ROW_FILLS[::-1]  # PDF layout is top-down; shared palette is bottom-up.


def generate(path):
    assert CELL - PIECE >= 3
    assert FOLDED[0] + 2 <= BOX_WIDTH and FOLDED[1] + 2 <= BOX_LENGTH
    # Four tiles per layer fit as a 2 × 2 square; allow 1 mm for paper and folds.
    assert 2 * PIECE + 2 <= min(BOX_WIDTH, BOX_LENGTH) and 2 * 15 + 1 <= BOX_DEPTH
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

    x, y = (210 - 3 * CELL) / 2, 35
    w, h = 3 * CELL, 4 * CELL
    for row, colors in enumerate(ROWS):
        for col, color in enumerate(colors):
            rect(x + col * CELL, y + row * CELL, CELL, CELL, color)

    c.setStrokeColor(HexColor(INK))
    c.setLineWidth(1)
    for col in (1, 2):
        line(x + col * CELL, y, x + col * CELL, y + h)
    for row in (1, 2, 3):
        line(x, y + row * CELL, x + w, y + row * CELL)
    c.setLineWidth(1.7)
    rect(x, y, w, h)

    # The only fold runs through the centre, along the existing grid line.
    c.setStrokeColor(HexColor(GUIDE))
    c.setLineWidth(.9)
    c.setDash(2.4, 2)
    mid = y + h / 2
    line(x - 9, mid, x - 1, mid)
    line(x + w + 1, mid, x + w + 9, mid)
    c.setDash()

    label(33, 225, "1. Wytnij po grubej ramce.", 10)
    label(33, 233, "2. Złóż raz na pół po środkowej linii, między rzędami 2 i 3.", 10)
    label(33, 241, "3. Włóż planszę do pudełka razem z pionkami.", 10)
    label(33, 257, f"{w} × {h} mm po wycięciu  •  {FOLDED[0]} × {FOLDED[1]} mm po złożeniu", 8.7, True, GUIDE)
    label(33, 264, f"Pola {CELL} × {CELL} mm na pionki {PIECE} × {PIECE} mm", 8.7, color=GUIDE)
    label(33, 274, "A4, skala 100%  •  zwykły papier 80–100 g/m²", 8.4, color=GUIDE)
    c.showPage()
    c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    generate(args.output)

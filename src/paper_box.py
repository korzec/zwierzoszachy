"""One-sheet A4 tuck-top storage box for eight 40 × 40 × 15 mm pieces."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from artwork import character, svg, tile, tints
from board_colors import ROW_FILLS

REPO_URL = "https://github.com/korzec/zwierzoszachy"
FONTS = Path("/usr/share/fonts/truetype/dejavu")
CUT, FOLD, INK = "#253533", "#47616a", "#243a33"
BASE, WALL, LID, FLAP = "#f3f6f2", "#e7f0e9", "#edf3ee", "#dce9df"

# Nominal inside sizes, measured between fold lines, in millimetres.
BOX_WIDTH, BOX_LENGTH, BOX_DEPTH = 132, 90, 33
X0, X1 = 105 - BOX_WIDTH / 2, 105 + BOX_WIDTH / 2
L, R = X0 - BOX_DEPTH, X1 + BOX_DEPTH
TONGUE, LID_TOP = 7, 24
LID_BOTTOM = LID_TOP + BOX_LENGTH
BASE_TOP = LID_BOTTOM + BOX_DEPTH
BASE_BOTTOM = BASE_TOP + BOX_LENGTH
FRONT_BOTTOM = BASE_BOTTOM + BOX_DEPTH

# All coordinates are millimetres from the top left of A4.
OUTLINE = [(X0+3.5,TONGUE),(X1-3.5,TONGUE),(X1,TONGUE+5),(X1,LID_TOP),
           (X1+12,LID_TOP+5),(X1+12,LID_BOTTOM-6),(X1,LID_BOTTOM),
           (X1,BASE_TOP),(X1+9,BASE_TOP-17),(R-2,BASE_TOP-17),(R,BASE_TOP),
           (R,BASE_BOTTOM),(R-2,BASE_BOTTOM+17),(X1+9,BASE_BOTTOM+17),(X1,BASE_BOTTOM),
           (X1,FRONT_BOTTOM),(X0,FRONT_BOTTOM),
           (X0,BASE_BOTTOM),(X0-9,BASE_BOTTOM+17),(L+2,BASE_BOTTOM+17),(L,BASE_BOTTOM),
           (L,BASE_TOP),(L+2,BASE_TOP-17),(X0-9,BASE_TOP-17),(X0,BASE_TOP),
           (X0,LID_BOTTOM),(X0-12,LID_BOTTOM-6),(X0-12,LID_TOP+5),(X0,LID_TOP),
           (X0,TONGUE+5)]
CREASES = [
    (X0,LID_TOP,X1,LID_TOP), (X0,LID_BOTTOM,X1,LID_BOTTOM),
    (X0,BASE_TOP,X1,BASE_TOP), (X0,BASE_BOTTOM,X1,BASE_BOTTOM),
    (X0,LID_TOP,X0,LID_BOTTOM), (X1,LID_TOP,X1,LID_BOTTOM),
    (X0,BASE_TOP,X0,BASE_BOTTOM), (X1,BASE_TOP,X1,BASE_BOTTOM),
    (L,BASE_TOP,X0,BASE_TOP), (X1,BASE_TOP,R,BASE_TOP),
    (L,BASE_BOTTOM,X0,BASE_BOTTOM), (X1,BASE_BOTTOM,R,BASE_BOTTOM),
]
TABS = [((L,y),(X0,y),(X0-9,y+dy),(L+2,y+dy)) for y,dy in
        ((BASE_TOP,-17),(BASE_BOTTOM,17))]
TABS += [((X1,y),(R,y),(R-2,y+dy),(X1+9,y+dy)) for y,dy in
         ((BASE_TOP,-17),(BASE_BOTTOM,17))]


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
    rect(X0, LID_TOP, BOX_WIDTH, BOX_LENGTH, LID)
    rect(X0, BASE_TOP, BOX_WIDTH, BOX_LENGTH, BASE)
    for tab in TABS:
        polygon(tab, FLAP)
    c.setStrokeColor(HexColor(CUT))
    c.setLineWidth(.9)
    polygon(OUTLINE)
    c.setStrokeColor(HexColor(FOLD))
    # Thin, continuous fold lines are distinct from the 0.9 pt cut outline.
    c.setLineWidth(.22)
    for crease in CREASES:
        line(*crease)

    label(105, LID_TOP-6, "WSUŃ DO ŚRODKA", 6.7, True, color=FOLD)
    # Original four-square logo, centred above the title.
    lid_centre = (LID_TOP + LID_BOTTOM) / 2
    for x, color in ((94.5, "#335958"), (106.5, "#729481")):
        for y in (lid_centre - 21, lid_centre - 9):
            c.setFillColor(HexColor(color))
            c.roundRect(x * mm, height(y + 9), 9 * mm, 9 * mm, 1.75 * mm, fill=1, stroke=0)
            c.setFillColor(HexColor("#f8f6e8"))
            c.circle((x + 4.5) * mm, height(y + 4.5), 1 * mm, fill=1, stroke=0)
    label(105, lid_centre + 14, "Zwierzoszachy", 24, True)

    # Orient one animal on each wall so it is upright when the box is folded.
    walls = (
        ((L+X0)/2, (BASE_TOP+BASE_BOTTOM)/2, 90, "giraffe", ()),
        ((X1+R)/2, (BASE_TOP+BASE_BOTTOM)/2, -90, "elephant", ()),
        (105, (BASE_BOTTOM+FRONT_BOTTOM)/2, 180, "lion",
         (("2 graczy  ·  ok. 10 min", 11, 0, None),)),
        (105, (LID_BOTTOM+BASE_TOP)/2, 0, "chick",
         (("Wydrukuj swoją własną kopię", 9.5, 3.7, None),
          ("github.com/korzec/zwierzoszachy", 8.7, -3, REPO_URL))),
    )
    radius = 10.5 * mm
    with TemporaryDirectory() as temp_dir:
        for x, y, angle, key, lines in walls:
            source = Path(temp_dir) / f"{key}.svg"
            target = source.with_suffix(".png")
            source.write_text(svg(character(key), 32, 32, "-16 -16 32 32"),
                              encoding="utf-8")
            subprocess.run(["inkscape", str(source), "--export-width=320",
                            "--export-filename=" + str(target)], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            c.saveState()
            c.translate(*pt(x, y))
            c.rotate(angle)

            # Centre the badge alone, or the badge and its adjacent text together.
            text_width = max((pdfmetrics.stringWidth(value, "Bold", size)
                              for value, size, _, _ in lines), default=0)
            gap = 7 * mm if lines else 0
            art_x = -(text_width + gap) / 2
            text_x = radius + gap / 2
            c.setFillColor(HexColor(tints[key]))
            c.circle(art_x, 0, radius, fill=1, stroke=0)
            c.drawImage(ImageReader(str(target)), art_x - 10 * mm,
                        -10 * mm, 20 * mm, 20 * mm, mask="auto")
            for value, size, dy, hyperlink in lines:
                c.setFillColor(HexColor(INK))
                c.setFont("Bold", size)
                baseline = dy * mm - size * .34
                c.drawCentredString(text_x, baseline, value)
                if hyperlink:
                    half = pdfmetrics.stringWidth(value, "Bold", size) / 2
                    c.linkURL(hyperlink, (text_x-half, baseline-2, text_x+half, baseline+size),
                              relative=1, thickness=0)
            c.restoreState()
    # Put the quick rules on the outside of the bottom, not on a cut-off tab.
    label(X0+7, BASE_TOP+12, "Jak grać", 18, True, align="left")
    label(X0+25, BASE_TOP+23, "Ustawienie na start", 8.3, True)
    cell = 12
    grid = []
    setup = (("giraffe", "lion", "elephant"), (None, "chick", None),
             (None, "chick", None), ("elephant", "lion", "giraffe"))
    for row, pieces in enumerate(setup):
        for col, key in enumerate(pieces):
            color = ROW_FILLS[3-row][col]
            x, y = col*cell, row*cell
            grid.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" '
                        f'fill="{color}" stroke="#47616a" stroke-width=".27"/>')
            if key:
                angle = 180 if row < 2 else 0
                grid.append(f'<g transform="translate({x+cell/2} {y+cell/2}) '
                            f'rotate({angle}) scale(.245)">{tile(key, "color", 0, 0)}</g>')
    with TemporaryDirectory() as temp_dir:
        source = Path(temp_dir) / "setup.svg"
        target = source.with_suffix(".png")
        source.write_text(svg("".join(grid), 37, 49, "-.5 -.5 37 49"), encoding="utf-8")
        subprocess.run(["inkscape", str(source), "--export-width=700",
                        "--export-filename=" + str(target)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        c.drawImage(ImageReader(str(target)), (X0+6.5)*mm, height(BASE_TOP+76),
                    37*mm, 49*mm, mask="auto")
    label(X0+25, BASE_TOP+82, "Przykład: Łap Lwa", 8.3, color=FOLD)

    rules = (
        ("Ruch lub wystawienie",
         "Na zmianę: przesuń pionek o jedno pole w kierunku kropki albo wystaw zbity pionek na puste pole."),
        ("Zbijanie",
         "Wejdź na pole rywala, a jego pionek zabierz. Na własny pionek nie wchodzisz."),
        ("Promocja",
         "Kurczak po ruchu do ostatniego rzędu staje się kurą. Zbitą kurę wystaw jako kurczaka."),
        ("Wygrana",
         "Złap lwa rywala albo dojdź swoim lwem do ostatniego rzędu, tak by nie dało się go zbić w następnym ruchu."),
    )
    y = BASE_TOP+24
    for heading, paragraph in rules:
        label(X0+50, y, heading, 10.1, True, align="left")
        for value in simpleSplit(paragraph, "Body", 9.2, (BOX_WIDTH-57)*mm):
            y += 3.9
            label(X0+50, y, value, 9.2, align="left")
        y += 5.8
    assert y-5.8 < BASE_BOTTOM-5

    for x in ((L+X0)/2, (X1+R)/2):
        for y in (BASE_TOP-7, BASE_BOTTOM+10.5):
            label(x, y, "KLEJ", 7, True, color=FOLD)

    label(105, 276, "1. Wytnij po grubej linii.  2. Zagnij po cienkich liniach.", 8.4)
    label(105, 281, "3. Przyklej cztery zakładki od środka do przedniej i tylnej ścianki.", 8.4)
    label(105, 286, "4. Zagnij boczne klapki wieczka do środka i wsuń górny języczek.", 8.4)
    label(105, 291, f"A4, skala 100% · papier 160–220 g/m² · {BOX_WIDTH} × {BOX_LENGTH} × {BOX_DEPTH} mm", 7.6, color=FOLD)
    c.showPage()
    c.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    generate(args.output)

"""One-sheet A4 tuck-top storage box for eight 40 × 40 × 15 mm pieces."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from artwork import character, svg, tints

REPO_URL = "https://github.com/korzec/zwierzoszachy"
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

    label(105, 21, "WSUŃ DO ŚRODKA", 6.7, True, color=FOLD)
    label(105, 72, "Zwierzoszachy", 24, True)

    # Place outward-facing art so it stands upright once the walls fold up.
    with TemporaryDirectory() as temp_dir:
        for x, y, angle, keys in (
            (47, 184.5, 90, ("lion", "giraffe")),
            (163, 184.5, -90, ("elephant", "chick")),
        ):
            c.saveState()
            c.translate(*pt(x, y))
            c.rotate(angle)
            for offset, key in zip((-15, 15), keys):
                source = Path(temp_dir) / f"{key}.svg"
                target = source.with_suffix(".png")
                source.write_text(svg(character(key), 32, 32, "-16 -16 32 32"),
                                  encoding="utf-8")
                subprocess.run(["inkscape", str(source), "--export-width=320",
                                "--export-filename=" + str(target)], check=True,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                c.setFillColor(HexColor(tints[key]))
                c.circle(offset * mm, 0, 10.5 * mm, fill=1, stroke=0)
                c.drawImage(ImageReader(str(target)), (offset - 10) * mm,
                            -10 * mm, 20 * mm, 20 * mm, mask="auto")
            c.restoreState()

    def side_text(x, y, angle, value, size, hyperlink=None):
        c.saveState()
        c.translate(*pt(x, y))
        c.rotate(angle)
        c.setFillColor(HexColor(INK))
        c.setFont("Bold", size)
        c.drawCentredString(0, -size * .34, value)
        if hyperlink:
            half = pdfmetrics.stringWidth(value, "Bold", size) / 2
            c.linkURL(hyperlink, (-half, -size, half, size), relative=1, thickness=0)
        c.restoreState()

    side_text(105, 242.5, 180, "2 graczy  ·  ok. 10 min", 11)
    side_text(105, 122.8, 0, "Wydrukuj swoją własną kopię", 9.5)
    side_text(105, 129.5, 0, "github.com/korzec/zwierzoszachy", 8.7, REPO_URL)
    for x in (45.5, 164.5):
        for y in (136, 236.5):
            label(x, y, "KLEJ", 7, True, color=FOLD)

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

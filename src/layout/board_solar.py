"""Print-friendly orbital board for the Solar System variant."""
from math import sin, cos, pi
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from board_geometry import CELL, begin_compact_art, cut_fold_guides


def make_board(output, pictures):
    for name, font in [('SolarTitle', 'DejaVuSerif-Bold'), ('SolarLabel', 'DejaVuSans-Bold'),
                       ('SolarBody', 'DejaVuSans')]:
        pdfmetrics.registerFont(TTFont(name, str(Path('/usr/share/fonts/truetype/dejavu') / (font + '.ttf'))))
    c = canvas.Canvas(str(output), pagesize=A4, pageCompression=1)
    c.setTitle('Zwierzoszachy | Układ Słoneczny | Plansza A4')
    c.scale(mm, mm)

    def label(title, x, y, font, size, colour, center=False):
        c.setFont(font, size)
        c.setFillColor(HexColor(colour))
        (c.drawCentredString if center else c.drawString)(x, y, title)

    def star(x, y, size, colour):
        c.setFillColor(HexColor(colour))
        p = c.beginPath()
        for i in range(8):
            a = i * pi/4
            r = size if i % 2 == 0 else size*.27
            (p.moveTo if i == 0 else p.lineTo)(x + r*cos(a), y + r*sin(a))
        p.close()
        c.drawPath(p, fill=1, stroke=0)

    navy, indigo, gold = '#26375C', '#454F83', '#A76328'
    label('ZWIERZOSZACHY  /  PLANSZA DO GRY', 17, 279, 'SolarLabel', 3.4, indigo)
    label('Układ Słoneczny', 16, 261, 'SolarTitle', 12.5, navy)
    c.setStrokeColor(HexColor('#CED3E5'))
    c.setLineWidth(.38)
    c.line(16, 251, 194, 251)
    for x, y, size in [(187,272,4.7),(177,278,2.4),(193,281,2.2)]:
        star(x, y, size, gold)

    begin_compact_art(c)
    c.setFillColor(HexColor('#F4F4FA'))
    c.roundRect(11, 25, 188, 219, 7, fill=1, stroke=0)
    # Twelve unobstructed squares; the bases are blue and green.
    rows = (('#A6D8AF','#C5E7C8'),('#FBFAFE','#F2F1F8'),
            ('#FCFDFF','#ECF1FA'),('#9DC8EF','#C3DEF5'))
    for row, colours in enumerate(rows):
        for col in range(3):
            c.setFillColor(HexColor(colours[col % 2]))
            c.rect(33+col*48,39+row*48,48,48,fill=1,stroke=0)
    c.setStrokeColor(HexColor('#596889'))
    c.setLineWidth(.52)
    c.rect(33,39,144,192)
    for i in (1, 2):
        c.line(33 + 48*i, 39, 33 + 48*i, 231)
    for i in (1, 2, 3):
        c.line(33, 39 + 48*i, 177, 39 + 48*i)
    for y, colour in [(39, '#397A58'),(183, '#366BA6')]:
        c.setStrokeColor(HexColor(colour))
        c.setLineWidth(.85)
        c.rect(33,y,144,48)

    # Constellations and little illustrations stay off the playing grid.
    for side in (22,188):
        points = [(side+(-1)**i*(4.3 if i%3==0 else 2.6), y)
                  for i, y in enumerate((33,47,63,92,107,117,146,162,183,211,235))]
        c.setStrokeColor(HexColor('#B9C1D8'))
        c.setLineWidth(.31)
        for i, ((x1,y1),(x2,y2)) in enumerate(zip(points, points[1:])):
            if i in (0,1,3,4,6,7,9):
                c.line(x1,y1,x2,y2)
        for i, (x,y) in enumerate(points):
            star(x,y,1.8 if i%3==0 else 1.15, gold if i%3==0 else indigo)
    for k, x, y in [('sun',22,201),('mercury',188,195),('venus',188,76),
                    ('rocket',22,131),('moon',188,129)]:
        c.drawImage(pictures[k],x-8.8,y-8.8,17.6,17.6,mask='auto')
    c.restoreState()
    cut_fold_guides(c)
    label(f'3 × 4 • POLA {CELL} MM • PIONKI 40 MM • PO ZŁOŻENIU 129 × 86 MM', 105, 18, 'SolarLabel', 3.0, indigo, True)
    label('Wytnij po grubej ramce; zegnij między rzędami 2 i 3. Drukuj 100%.', 105, 10, 'SolarBody', 2.8, indigo, True)
    c.showPage()
    c.save()

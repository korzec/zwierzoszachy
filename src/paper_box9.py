"""A4 template for a reinforced cardboard 9×9 storage box."""
from pathlib import Path
import argparse
import subprocess
from tempfile import TemporaryDirectory
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate(path):
    for name, font in [('Body','DejaVuSans'),('Bold','DejaVuSans-Bold')]:
        pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+font+'.ttf'))
    c=canvas.Canvas(str(path),pagesize=A4,invariant=True)
    c.setTitle('Zwierzoszachy 9×9 – pudełko')
    def rect(x,y,w,h,fill=None):
        if fill:c.setFillColor(HexColor(fill))
        c.setStrokeColor(HexColor('#263b35'));c.setLineWidth(.85);c.setDash()
        c.rect(x*mm,(297-y-h)*mm,w*mm,h*mm,fill=bool(fill),stroke=1)
    def line(x,y,x2,y2,dash=False):
        c.setStrokeColor(HexColor('#385b4d'));c.setLineWidth(.35 if dash else .85)
        c.setDash(2,2) if dash else c.setDash()
        c.line(x*mm,(297-y)*mm,x2*mm,(297-y2)*mm);c.setDash()
    def text(x,y,s,size=9,bold=False):
        c.setFillColor(HexColor('#263b35'));c.setFont('Bold' if bold else 'Body',size)
        c.drawCentredString(x*mm,(297-y)*mm,s)
    def face(w,l,h,label):
        # Face and two short walls in one piece. Two long walls are separate.
        x=(210-w)/2;y=(297-l)/2
        rect(x,y-h,w,l+2*h,'#ffffff')
        line(x,y,x+w,y,True);line(x,y+l,x+w,y+l,True)
        text(105,y-h/2+1,'ZAGNIJ NA NIEZADRUKOWANĄ STRONĘ • ŚCIANKA',8,True)
        text(105,y+l+h/2+1,'ZAGNIJ NA NIEZADRUKOWANĄ STRONĘ • ŚCIANKA',8,True)
        text(105,y+30,'Zwierzoszachy',24,True);text(105,y+41,'9 × 9  •  '+label,12)
        # Decorative board icon; no confusion with cutting/crease lines.
        cell=8
        for j in range(9):
            for i in range(9):
                c.setFillColor(HexColor('#d8e8d8' if j<3 else '#d3e5ed' if j>=6 else '#f5ead2'))
                c.setStrokeColor(HexColor('#8ba298'));c.setLineWidth(.3)
                c.rect((105-36+i*cell)*mm,(297-y-65-(j+1)*cell)*mm,cell*mm,cell*mm,fill=1,stroke=1)
        if label=='WIECZKO':
            art=Path(__file__).resolve().parents[1]/'art/Lap-Lwa-9x9/lion.png'
            c.drawImage(str(art), (105-20)*mm, (297-y-120)*mm, 40*mm, 40*mm, mask='auto')
        text(105,y+l-38,f'{w} × {l} mm • ścianki {h} mm',10,True)
        text(105,y+l-29,'Wzmocnij płaskie powierzchnie cienką tekturą.',8.5)
        text(105,y+l-22,'Przyklej dwie osobne ścianki z arkusza 3.',8.5)
        text(105,y+l-15,'Linia ciągła – cięcie; przerywana – zagięcie.',8)
        c.showPage()
    face(197,205,36,'DNO PUDEŁKA')
    face(200,208,16,'WIECZKO')
    # Long side strips, vertically placed; bottom glue tab and two end tabs.
    def strip(x,y,length,h,label):
        glue=9;end=10
        # vertical length, main wall width h, glue tab at left.
        # Cut stepped outline: independent end tabs and bottom glue tab.
        points=[(x+glue,y-end),(x+glue+h,y-end),(x+glue+h,y+length+end),
                (x+glue,y+length+end),(x+glue,y+length),(x,y+length),
                (x,y),(x+glue,y)]
        p=c.beginPath();p.moveTo(points[0][0]*mm,(297-points[0][1])*mm)
        for a,b in points[1:]:p.lineTo(a*mm,(297-b)*mm)
        p.close();c.setStrokeColor(HexColor('#263b35'));c.setFillColor(HexColor('#f5f8f3'));c.setLineWidth(.85);c.drawPath(p,stroke=1,fill=1)
        line(x+glue,y,x+glue+h,y,True);line(x+glue,y+length,x+glue+h,y+length,True)
        line(x+glue,y,x+glue,y+length,True)
        c.saveState();c.translate((x+glue+h/2)*mm,(297-y-length/2)*mm);c.rotate(90);c.setFont('Bold',11);c.setFillColor(HexColor('#263b35'));c.drawCentredString(0,0,label);c.restoreState()
        c.saveState();c.translate((x+glue/2)*mm,(297-y-length/2)*mm);c.rotate(90);c.setFont('Body',7);c.drawCentredString(0,0,'KLEJ DO DNA / WIECZKA');c.restoreState()
    text(105,13,'ŚCIANKI BOCZNE • A4 • SKALA 100%',11,True)
    for i,x in enumerate((7,57)):strip(x,32,205,36,f'DNO {i+1}/2')
    for i,x in enumerate((111,143)):strip(x,32,208,16,f'WIECZKO {i+1}/2')
    text(105,267,'Wytnij, zagnij zakładki; przyklej do wnętrza dna i obu krótkich ścianek.',8)
    text(105,273,'Złóż planszę 387 × 387 mm wzdłuż dwóch szwów (193,5 × 193,5 mm).',8)
    text(105,279,'Pionki 40 × 40 × 15 mm: 5 × 4 w dwóch warstwach. Plansza na górze.',8)
    line(80,286,130,286);line(80,284,80,288);line(130,284,130,288)
    text(105,292,'Linia kontrolna 50 mm',7.5)
    c.showPage();c.save()
def preview(pdf, output):
    with TemporaryDirectory() as temp:
        prefix=Path(temp)/'page'
        subprocess.run(['pdftoppm','-f','1','-l','3','-scale-to','650','-png',str(pdf),str(prefix)],check=True)
        ims=[Image.open(f'{prefix}-{i}.png').convert('RGB') for i in range(1,4)]
        out=Image.new('RGB',(sum(i.width for i in ims)+24,ims[0].height+8),'#e1e7e4')
        x=4
        for im in ims:
            out.paste(im,(x,4));x+=im.width+8
        out.thumbnail((980,440));output.parent.mkdir(parents=True,exist_ok=True);out.save(output,optimize=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);parser.add_argument('--preview',type=Path)
    opts=parser.parse_args();opts.output.parent.mkdir(parents=True,exist_ok=True);generate(opts.output)
    if opts.preview:preview(opts.output,opts.preview)

"""Two A4 sheets for 40 full-size pawns and a folded 9×9 board; tape assembly."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate(path):
    N=197; L=203; H=34.5
    W=199; D=205; R=5.5
    assert 4*40<N and 5*40<L and 193.5<min(N,L)
    assert 30+2<H
    for name,f in [('Body','DejaVuSans'),('Bold','DejaVuSans-Bold')]:
        pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+f+'.ttf'))
    c=canvas.Canvas(str(path),pagesize=A4,invariant=True)
    c.setTitle('Zwierzoszachy 9×9 – pudełko 2 A4')
    ink=HexColor('#263b35')
    def cut(x,y,w,h):
        assert x>=3.5 and x+w<=206.5 and y>=5 and y+h<=292
        c.setStrokeColor(ink);c.setLineWidth(.65);c.setDash()
        c.rect(x*mm,(297-y-h)*mm,w*mm,h*mm,fill=0,stroke=1)
    def fold(x,y,w):
        c.setStrokeColor(ink);c.setLineWidth(.35);c.setDash(2,2)
        c.line(x*mm,(297-y)*mm,(x+w)*mm,(297-y)*mm);c.setDash()
    def txt(x,y,s,sz=8,bold=False):
        c.setFillColor(ink);c.setFont('Bold' if bold else 'Body',sz)
        c.drawCentredString(x*mm,(297-y)*mm,s)
    def control(x,y):
        c.setStrokeColor(ink);c.setLineWidth(.5)
        c.line(x*mm,(297-y)*mm,(x+50)*mm,(297-y)*mm)
        for a in (x,x+50):c.line(a*mm,(296-y)*mm,a*mm,(298-y)*mm)
        txt(x+25,y+4,'50 mm',7)
    def strip(y,h,label):
        cut(3.5,y,203,h);txt(105,y+h/2+1,label,7,True)
    # Sheet 1: base net (272 mm) plus two very shallow edge strips of lid.
    strip(5,R,'C • BOK WIECZKA 1')
    x=(210-N)/2;y=12.5+H
    cut(x,12.5,N,L+2*H);fold(x,y,N);fold(x,y+L,N)
    txt(105,30,'A • ZAGNIJ ŚCIANKĘ',9,True)
    txt(105,265,'A • ZAGNIJ ŚCIANKĘ',9,True)
    txt(105,74,'Zwierzoszachy',24,True);txt(105,86,'9 × 9 • DNO A',14,True)
    txt(105,100,'197 × 203 × 34,5 mm (wewnątrz)',10)
    # Show how to lay 20 pawns (two layers); diagram not a cutting pattern.
    cx=105-5*12.5/2;cy=113
    for row in range(4):
        for col in range(5):
            c.setFillColor(HexColor('#e8f0e8'));c.setStrokeColor(HexColor('#8ba298'));c.setLineWidth(.4)
            c.roundRect((cx+col*12.5)*mm,(297-cy-(row+1)*12.5)*mm,12*mm,12*mm,1*mm,fill=1,stroke=1)
    txt(105,171,'5 × 4 pionków w dwóch warstwach • plansza na górze',9)
    txt(105,185,'Drukuj 100% na kartonie 200–300 g/m².',10,True)
    txt(105,193,'Wytnij A i B (arkusz 2). Zagnij A, przyklej B taśmą',9)
    txt(105,199,'wzdłuż dna i w czterech narożnikach; wzmocnij od środka.',9)
    txt(105,207,'Planszę złóż do 193,5 × 193,5 mm. Pionki: 40 × 40 × 15 mm.',8.5)
    txt(105,217,'Linia ciągła: cięcie • przerywana: zagięcie.',8)
    control(80,230)
    strip(286.5,R,'C • BOK WIECZKA 2')
    c.showPage()
    # Sheet 2: lid net (216 mm) and two full side walls, taped rather than glued.
    x=(210-W)/2;y=5+R
    cut(x,5,W,D+2*R);fold(x,y,W);fold(x,y+D,W)
    txt(105,8.8,'D • ZAGNIJ',7,True);txt(105,219.4,'D • ZAGNIJ',7,True)
    txt(105,36,'Zwierzoszachy',26,True);txt(105,49,'9 × 9 • WIECZKO D',14)
    a=Path(__file__).resolve().parents[1]/'art/Lap-Lwa-9x9/lion.png'
    c.drawImage(str(a),75*mm,(297-120)*mm,60*mm,60*mm,mask='auto')
    txt(105,139,'199 × 205 mm • rant 5,5 mm',10,True)
    txt(105,153,'Zagnij obie krawędzie D na niezadrukowaną stronę.',9)
    txt(105,160,'Przyklej paski C z arkusza 1 taśmą jako długie boki.',9)
    txt(105,167,'Wycentruj paski C (1 mm luzu z każdego końca).',9)
    txt(105,174,'Połącz narożniki taśmą. Do transportu użyj gumki.',9)
    txt(105,188,'Wzmocnij płaskie powierzchnie cienką tekturą od zewnątrz.',8)
    txt(105,196,'Bez zakładek klejowych: wszystkie łączenia na taśmę.',8,True)
    strip(222,H,'B • DŁUGA ŚCIANKA DNA 1')
    strip(257.5,H,'B • DŁUGA ŚCIANKA DNA 2')
    c.showPage();c.save()
def preview(pdf,output):
    with TemporaryDirectory() as tmp:
        prefix=Path(tmp)/'page'
        subprocess.run(['pdftoppm','-f','1','-l','2','-scale-to','680','-png',str(pdf),str(prefix)],check=True)
        ims=[Image.open(f'{prefix}-{i}.png').convert('RGB') for i in (1,2)]
        out=Image.new('RGB',(sum(x.width for x in ims)+16,ims[0].height+8),'#e1e7e4')
        out.paste(ims[0],(4,4));out.paste(ims[1],(ims[0].width+12,4))
        out.thumbnail((900,600));output.parent.mkdir(parents=True,exist_ok=True);out.save(output,optimize=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--preview',type=Path)
    a=p.parse_args();a.output.parent.mkdir(parents=True,exist_ok=True);generate(a.output)
    if a.preview:preview(a.output,a.preview)

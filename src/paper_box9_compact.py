"""Two A4 sheets, exactly two cut-out pieces; 40 pawns stored upright."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from paper_box9_common import BoxArt, ANIMALS, preview, INK
from shogi9 import KEYS, NAMES

# Eight rows of 15 mm thick pawns by five 40 mm wide.
BW,BL,BH=132,202,34
LW,LL,LH=135,205,34
assert BW>8*15 and BL>5*40
# Both halves have equal wall height and overlap when the folded board raises the roof.
assert BH==LH
assert BH+LH>40+5
assert BW>193.5/2 and BL>193.5
# Folding in thirds yields 129 × 129 mm; the smaller 3×4 board folds to 129 × 86 mm.
assert BW>=3*43+3 and BL>=3*43+3
assert BW+2*BH<=203 and BL+2*BH<=287
assert LW+2*LH<=203 and LL+2*LH<=287
assert LW>BW+2 and LL>BL+2

def net(a,w,l,h):
    """One continuous cross-shaped cutout with four integral glue tabs."""
    x=(210-w)/2;y=(297-l)/2
    X=x+w;Y=y+l;t=10
    assert x-h>=3.5 and y-h>=5 and X+h<=206.5 and Y+h<=292
    a.cut_polygon([
        (x-t,y-h+3),(x-7,y-h),(X+7,y-h),(X+t,y-h+3),
        (X+t,y-3),(X,y),(X+h,y),(X+h,Y),(X,Y),
        (X+t,Y+3),(X+t,Y+h-3),(X+7,Y+h),
        (x-7,Y+h),(x-t,Y+h-3),(x-t,Y+3),(x,Y),
        (x-h,Y),(x-h,y),(x,y),(x-t,y-3)
    ])
    for x0,y0,x1,y1 in [(x,y,X,y),(x,Y,X,Y),(x,y,x,Y),(X,y,X,Y),
                          (x,y-h,x,y),(X,y-h,X,y),(x,Y,x,Y+h),(X,Y,X,Y+h)]:
        a.fold(x0,y0,x1,y1)
    for xx in (x-t/2,X+t/2):
        a.text(xx,y-h/2+1,'KLEJ',6,True)
        a.text(xx,Y+h/2+1,'KLEJ',6,True)
    return x,y

def long_wall(a,keys,x,y,w,h,angle,brand):
    # Rotate the art and labels towards the free edge of each wall.
    for i,k in enumerate(keys):a.photo(k,'animal',x+w/2,y+h*(.18+.64*i),30,angle)
    c=a.c;c.saveState();c.translate((x+w/2)*mm,(297-y-h/2)*mm);c.rotate(angle)
    c.setFillColor(INK)
    if brand=='game':
        c.setFont('Bold',11);c.drawCentredString(0,-3,'2 graczy · 30–60 min')
    else:
        c.setFont('Bold',10);c.drawCentredString(0,4*mm,'Wydrukuj swoją własną kopię')
        url='github.com/korzec/zwierzoszachy'
        c.setFont('Body',9);c.drawCentredString(0,-3*mm,url)
        half=pdfmetrics.stringWidth(url,'Body',9)/2
        c.linkURL('https://'+url,(-half,-3*mm-2,half,-3*mm+9),relative=1,thickness=0)
    c.restoreState()

def bottom(a,x,y,w,l):
    a.text(x+w/2,y+12,'Jak grać?',19,True)
    a.setup(x+(w-78.3)/2,y+17)
    yy=y+105
    for heading,body in [
        ('Cel i tura','Daj mata lwu rywala. Przesuń pionek albo wystaw zbity. Na polu rywala zbijasz jego figurę. Nie zostawiaj własnego lwa pod atakiem.'),
        ('Promocja','Gdy ruch zaczyna się lub kończy w 3 ostatnich rzędach, możesz odwrócić figurę z gwiazdką. Kurczak i warchlak muszą awansować na ostatnim rzędzie, zając na dwóch ostatnich.'),
        ('Zrzutka','Wystaw niepromowany pionek na legalne, puste pole. Jeden własny niepromowany kurczak w kolumnie; nie daj mata jego zrzutką.'),
        ('Ruchy','Kropka = cel, trójkąt = dowolny zasięg; tylko zając skacze (2 naprzód i 1 w bok). Gwiazdka = awans. Po awansie słoń zyskuje krok prosto, żyrafa po skosie; pozostałe awansujące figury chodzą jak pies.'),
        ('Remis','Zwykle po 4 powtórzeniach pozycji; przy ciągłym szachu przegrywa szachujący.')
    ]:
        a.text(x+4,yy,heading,8.5,True,False);yy+=3.8
        for line in simpleSplit(body,'Body',7.8,(w-8)*mm):
            a.text(x+4,yy,line,7.8,False,False);yy+=3.5
        yy+=1.5
    a.text(x+4,yy,'Montaż i pakowanie',8.5,True,False);yy+=3.8
    assembly='Drukuj 100%. Tnij grube linie; zagnij wzdłuż cienkich znaczników. Sklej 4 zakładki każdego elementu. Pionki ustaw pionowo: 8 × 5. Planszę złóż do 96,75 × 193,5 mm lub w trzecie części do 129 × 129 mm. Włóż na wierzch. Nasuń wieczko na dno; oba mają ścianki 34 mm. Zabezpiecz gumką.'
    for line in simpleSplit(assembly,'Body',7.5,(w-8)*mm):
        a.text(x+4,yy,line,7.5,False,False);yy+=3.4
    a.control((210-50)/2,yy+2)
    assert yy+7<y+l,(yy,y+l)

def short_wall(a,keys,x,y,w,h,angle,lines):
    for i,k in enumerate(keys):
        a.photo(k,'animal',x+w*(.16+.68*i),y+h/2,26,angle)
    c=a.c;c.saveState();c.translate((x+w/2)*mm,(297-y-h/2)*mm);c.rotate(angle)
    c.setFillColor(INK)
    if len(lines)==1:
        c.setFont('Bold',11);c.drawCentredString(0,-3,lines[0])
    else:
        c.setFont('Bold',10);c.drawCentredString(0,3*mm,lines[0])
        c.setFont('Body',8.5);c.drawCentredString(0,-3*mm,lines[1])
    c.restoreState()

def lid(a,x,y,w,l):
    # Nothing but the name and eight base pawn illustrations on the lid face.
    a.text(x+w/2,y+15,'Zwierzoszachy',23,True)
    for i,k in enumerate(KEYS):
        row,col=divmod(i,2)
        cx=x+w/2+(col-.5)*49;cy=y+39+row*44
        a.photo(k,'pawn',cx,cy,35)

def generate(path):
    c=canvas.Canvas(str(path),pagesize=A4,invariant=True)
    c.setTitle('Zwierzoszachy 9×9 – pudełko z dwóch części')
    with TemporaryDirectory() as tmp:
        a=BoxArt(c,tmp)
        # Illustrated lid first: top of each animal faces the lid's centre,
        # so it is upright on the assembled cover.
        x,y=net(a,LW,LL,LH)
        short_wall(a,ANIMALS[2],x,y-LH,LW,LH,180,("Łap Lwa","pełna drużyna 9 × 9"))
        short_wall(a,ANIMALS[3],x,y+LL,LW,LH,0,("40 pionków",))
        long_wall(a,ANIMALS[0],x-LH,y,LH,LL,-90,'game')
        long_wall(a,ANIMALS[1],x+LW,y,LH,LL,90,'repo')
        lid(a,x,y,LW,LL)
        c.showPage()
        # Matching-height tray: rules on the outside of its bottom.
        x,y=net(a,BW,BL,BH)
        bottom(a,x,y,BW,BL)
        c.showPage()
    c.save()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--preview',type=Path)
    a=p.parse_args();a.output.parent.mkdir(parents=True,exist_ok=True);generate(a.output)
    if a.preview:preview(a.output,a.preview,2)

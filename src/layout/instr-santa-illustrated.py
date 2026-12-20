from board_colors import BLUE_BASE, GREEN_BASE, ROW_FILLS
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from math import hypot
from profiles import profile_art
base=Path(__file__).resolve().parent
c=canvas.Canvas(str(base/'Zwierzoszachy-Lap-Mikolaja-instrukcja-A4.pdf'),pagesize=A4,pageCompression=1)
c.setTitle('Zwierzoszachy | Łap Mikołaja | Ilustrowana instrukcja')
c.setAuthor('Zwierzoszachy')
for k,f in [('Normal','DejaVuSans'),('Strong','DejaVuSans-Bold'),('Display','DejaVuSerif-Bold')]:
    pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/dejavu/'+f+'.ttf'))
pdfmetrics.registerFontFamily('Normal',normal='Normal',bold='Strong',italic='Normal',boldItalic='Strong')
ink='#283E45'; muted='#4A646A'; green='#28536A'; warm='#EDF4F7'; border='#D0DFE2'; white='#FFFFFF'
art={'C':c,'HexColor':HexColor,'math':__import__('math')}
source=(base.parent/'board_illustrated.py').read_text()
exec(source[source.index("dark="):source.index("# Board keeps")],art)
def hen():
    e,l,p,eye=[art[k] for k in ('ell','line','path','eye')]
    for x in (-2.4,2.4):
        l(x,-5,x,-8,'#A76339',.6); l(x,-8,x+1.4,-8,'#A76339',.6)
    for x,y in [(-6,-1),(-7,1),(-7.3,3)]: e(x,y,2,2.9,'#B46A49')
    e(-1,-1.7,6.35,5.25,'#DB9B63'); e(-1.5,-1.9,3.8,2.35,'#C77A53')
    for x,y,r in [(1.15,6.6,1.35),(2.6,7.2,1.5),(4.1,6.05,1.27)]: e(x,y,r,r,'#BD5149')
    e(2.4,2.9,4.2,4.35,'#F1C48E')
    e(4.5,-.4,1.15,1.86,'#BC514C')
    p([('M',5.7,3.0),('L',8.4,2.1),('L',5.8,1.35),('Z',)],'#DE8245')
    eye(3.55,3.63)
    e(2.1,1.46,1.0,.48,'#E79B80')
giraffe, elephant, santa, reindeer, elf, gift, star = profile_art(art,c)
animals=[santa,reindeer,elf,gift,star]
badges=['#F6DEDA','#F5E9D1','#DEEEE3','#F5E2DC','#FFF1CA']
names=['Mikołaj','Renifer','Elf','Prezent','Gwiazdka']
moves=[[(x,y) for y in [-1,0,1] for x in [-1,0,1] if x or y],
[(1,0),(-1,0),(0,1),(0,-1)],[(x,y) for x in [-1,1] for y in [-1,1]],
[(0,1)],[(0,1),(-1,1),(1,1),(-1,0),(1,0),(0,-1)]]
def box(x,y,w,h,fill,rad=12,stroke=None):
    c.setFillColor(HexColor(fill))
    if stroke: c.setStrokeColor(HexColor(stroke)); c.setLineWidth(.7)
    c.roundRect(x,y,w,h,rad,fill=1,stroke=int(bool(stroke)))
def disk(x,y,r,col):
    c.setFillColor(HexColor(col)); c.circle(x,y,r,stroke=0,fill=1)
def txt(s,x,y,size=11,font='Normal',co=ink,center=False):
    c.setFillColor(HexColor(co));c.setFont(font,size)
    (c.drawCentredString if center else c.drawString)(x,y,s)
def body(s,x,top,w,size=10.4,leading=15,co=ink):
    p=Paragraph(s,ParagraphStyle('copy',fontName='Normal',fontSize=size,leading=leading,textColor=HexColor(co)))
    _,h=p.wrap(w,500);p.drawOn(c,x,top-h);return top-h
def icon(i,x,y,s=1,face=1):
    c.saveState();c.translate(x,y);c.scale(face*s,s);animals[i]();c.restoreState()
def label(n,t,x,y):
    disk(x+10,y+5,10,green);txt(str(n),x+10,y+1,10,'Strong',white,True)
    txt(t,x+28,y,16,'Strong')
def arrow(x,y,a,b,col=green,w=1.35,head=3.0):
    dx=a-x;dy=b-y;l=hypot(dx,dy);u=dx/l;v=dy/l
    c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.setLineCap(1)
    c.line(x,y,a,b);c.line(a,b,a-head*u+head*.74*v,b-head*v-head*.74*u)
    c.line(a,b,a-head*u-head*.74*v,b-head*v+head*.74*u)
box(30,699,535,112,warm,18)
txt('ILUSTROWANA INSTRUKCJA',48,788,9,'Strong',muted)
txt('Zwierzoszachy',46,752,32,'Display',green)
txt('Łap Mikołaja',49,731,14,'Strong',green)
txt('2 graczy  •  8 pionków  •  plansza 3 × 4',49,712,10,'Normal')
icon(4,378,719,.65)
for i,x,y,sz in [(1,390,754,1.68),(0,439,756,2.12),(2,491,747,1.65),(3,535,742,1.36)]:
    disk(x,y,24 if i==0 else 20,badges[i]); icon(i,x,y,sz)
label(1,'Rozstawcie pionki',32,671)
body('Wybierzcie bazy: zieloną albo niebieską. Usiądźcie po swoich stronach i obróćcie pionki przodem do rywala, jak na rysunku.',35,649,233)
body('We własnej bazie ustaw Mikołaja, renifera i elfa. Na środkowym polu o rząd bliżej rywala ustaw prezent.',35,592,233)
body('Przy papierowych pionkach przyklej gwiazdkę z tyłu prezentu.',35,548,233,9.3,13,muted)
bx=335; by=504; d=36
for r,row in enumerate([(2,0,1),(None,3,None),(None,3,None),(1,0,2)]):
    for j,i in enumerate(row):
        x=bx+j*d;y=by+r*d
        box(x+1,y+1,d-2,d-2,ROW_FILLS[r][j],4)
        if i is not None: icon(i,x+d/2,y+d/2,1.02,face=-1 if j==2 else 1)
for yy, color, label_text in [(630, BLUE_BASE, 'NIEBIESKA BAZA'), (522, GREEN_BASE, 'ZIELONA BAZA')]:
    box(452,yy-7,107,14,color,7)
    txt(label_text,505.5,yy-2.7,8.5,'Strong','#FFFFFF',center=True)
label(2,'Ruszajcie się o jedno pole',32,478)
txt('Każda strzałka to dozwolony ruch. Góra diagramu oznacza „do przodu”.',35,456,10,'Normal',muted)
for i,(nm,ds) in enumerate(zip(names,['W każdą stronę','Prosto lub w bok','Po przekątnej','Tylko do przodu','Sześć kierunków'])):
    x=32+i*107; center=x+51.5
    box(x,313,103,127,'#FCFCF7',11,border)
    txt(nm,center,423,11.3,'Strong',center=True)
    cy=373;g=18
    for yy in (-1,0,1):
        for xx in (-1,0,1):
            box(center+xx*g-8,cy+yy*g-8,16,16,'#E9F1E8' if (xx,yy) in moves[i] else '#F1F2EC',3)
    disk(center,cy,12,badges[i]);icon(i,center,cy,.91)
    for vx,vy in moves[i]:
        l=hypot(vx,vy);arrow(center+vx*12.7/l,cy+vy*12.7/l,center+vx*21.5,cy+vy*21.5)
    txt(ds,center,330,8.5,'Normal',muted,True)
box(32,247,531,53,'#FAF0D8',10)
icon(3,52,273,.82);arrow(65,273,79,273,'#916842');icon(4,93,273,.82)
txt('Prezent zmienia się w gwiazdkę',111,279,11,'Strong')
body('Odwróć go po dojściu do ostatniego rzędu, nie po wystawieniu go tam.',111,269,432,9.4,12)
for x,n,heading in [(32,3,'Złap albo wystaw'),(302,4,'Jak wygrać?')]:
    box(x,65,261,167,'#F1F6EC' if n==3 else '#F9F4E7',12)
    label(n,heading,x+13,208)
body('W swojej kolejce <b>rusz jednym pionkiem</b> albo <b>wystaw zdobyty pionek</b> na puste pole, przodem do rywala.',45,189,233,10.2,14.4)
body('Gdy wejdziesz na pionek rywala, zdejmij go i zachowaj do ponownego wystawienia. Na własny pionek nie wchodzisz. Złapaną gwiazdkę wystawiasz jako prezent.',45,136,233,10.2,14.4)
body('<b>Złap Mikołaja przeciwnika.</b> Albo dojdź swoim Mikołajem do rzędu bazy przeciwnika. Wygrywasz, jeśli przeciwnik nie może tam złapać twojego Mikołaja w następnym ruchu.',315,189,233,10.2,14.4)
disk(508,93,20,badges[0]);icon(0,508,93,1.29)
body('Na podstawie Dōbutsu Shōgi  •  <link href="https://www.zlapmylwa.pl/wp-content/uploads/2018/04/zlapmy_lwa_instrukcja-2.pdf" color="#245746">Instrukcja polskiego wydawcy</link>',33,46,530,8.5,11,muted)
c.showPage();c.save()

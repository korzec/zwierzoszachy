from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import random, math
from board_colors import BLUE_BASE, GREEN_BASE, ROW_FILLS
from board_geometry import CELL, begin_compact_art, cut_fold_guides
for name,fn in [('Body','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Title','DejaVuSerif-Bold')]:
    pdfmetrics.registerFont(TTFont(name,f'/usr/share/fonts/truetype/dejavu/{fn}.ttf'))
C=canvas.Canvas('Zwierzoszachy-Lap-Lwa-plansza-A4.pdf',pagesize=A4,pageCompression=1)
C.setTitle('Zwierzoszachy | Łap Lwa | Plansza A4')
C.setAuthor('Bigos • ilustracje wektorowe')
C.scale(mm,mm)
dark='#294749'; tea='#618077'
def fill(v):C.setFillColor(HexColor(v))
def stroke(v):C.setStrokeColor(HexColor(v))
def ell(x,y,rx,ry,col):
    fill(col);C.ellipse(x-rx,y-ry,x+rx,y+ry,stroke=0,fill=1)
def line(x,y,a,b,col=dark,w=.45):
    stroke(col);C.setLineWidth(w);C.setLineCap(1);C.line(x,y,a,b)
def rect(x,y,w,h,r,col):
    fill(col);C.roundRect(x,y,w,h,r,fill=1,stroke=0)
def txt(s,x,y,size,face='Body',col=dark,align='center'):
    fill(col);C.setFont(face,size)
    (C.drawCentredString if align=='center' else C.drawString)(x,y,s)
def path(ops,c=None,s=None,w=.42):
    p=C.beginPath()
    for cmd,*args in ops:
        {'M':p.moveTo,'L':p.lineTo,'C':p.curveTo,'Z':p.close}[cmd](*args)
    if c:fill(c)
    if s:stroke(s);C.setLineWidth(w);C.setLineCap(1);C.setLineJoin(1)
    C.drawPath(p,fill=bool(c),stroke=bool(s))
def leaf(x,y,rot,sz,col,vein='#789383'):
    C.saveState();C.translate(x,y);C.rotate(rot);C.scale(sz,sz)
    path([('M',0,0),('C',-4,2,-4,7,0,10),('C',4,7,4,2,0,0),('Z',)],col)
    line(0,1.3,0,7.3,vein,.23)
    C.restoreState()
def shrub(x,y,rot,sz):
    C.saveState();C.translate(x,y);C.rotate(rot);C.scale(sz,sz)
    path([('M',0,0),('C',0,6,2,10,3,15)],s='#819b80')
    for a,b,r,k in [(1,4,40,.72),(2.3,7,-46,.68),(2.8,10,35,.64),(3,13,-13,.58)]:
        leaf(a,b,r,k,'#b1c29b')
    C.restoreState()
def eye(x,y):
    ell(x,y,.59,.79,dark);ell(x-.14,y+.25,.13,.16,'#ffffff')
def smile(x,y):
    path([('M',x-1.6,y),('C',x-.75,y-1,x+.72,y-1,x+1.6,y)],s=dark,w=.37)
def lion():
    for i in range(14):
        a=i*math.tau/14
        ell(7.5*math.cos(a),8.7*math.sin(a)+.2,3.8,4.2,'#bf693b')
    ell(0,.1,9.1,10,'#c9743d')
    for x in (-5.85,5.85):
        ell(x,6.65,3,3,'#e9ad5e');ell(x,6.85,1.6,1.65,'#d58b63')
    ell(0,.3,7.7,7.85,'#f3c674');ell(0,-3.15,4.9,3.0,'#fbe4ac')
    for x in (-3.05,3.05):eye(x,1.55)
    for x in (-5.2,5.2):ell(x,-1.2,1.0,.48,'#ec9c74')
    path([('M',-1.25,-2.2),('C',-1.5,-1.3,1.5,-1.3,1.25,-2.2),('L',0,-3.05),('Z',)],'#544047')
    smile(0,-3.65)
    for q in (-1,1):
        for dx,y in [(2.8,-2.2),(3.35,-3),(2.6,-3.18)]:ell(q*dx,y,.14,.15,'#92694f')
def giraffe():
    rect(-3.9,-12,8.0,13,3,'#eab65a')
    for x,y,rx,ry in [(-2,-8,1.25,1.25),(1.6,-6.5,1.35,1.5),(1,-10.7,1.2,1.05)]:
        ell(x,y,rx,ry,'#b97645')
    for x in (-2.65,2.65):
        line(x,5.9,x*1.17,10.6,'#be8547',1.45);ell(x*1.17,10.75,1.2,.9,'#a06542')
    ell(-5.0,4.95,2.7,1.52,'#dca255');ell(5.1,4.95,2.7,1.52,'#dca255')
    ell(0,1.9,5.65,6.25,'#f2c56c');ell(0,-1.42,5.35,2.5,'#f7d998')
    for x in (-2.43,2.43):eye(x,2.65)
    for x in (-1.6,1.6):ell(x,-1.12,.28,.34,'#846350')
    smile(0,-2.2)
def elephant():
    for x in (-5.65,5.65):
        ell(x,.8,4.2,6,'#81a6ab');ell(x,.5,2.55,3.65,'#c5b7c5')
    ell(0,1.3,6.65,6.5,'#9bbdc0')
    path([('M',-1,-1.8),('C',-3,-6.4,-.9,-9.6,2.05,-9.65),('C',5.9,-10,7.7,-6.7,5.8,-5.7),('C',4.6,-5,4.45,-8,2.4,-7.55),('C',1.15,-7.3,2.05,-5.2,2.85,-3.1),('Z',)],'#9bbdc0')
    for x in (-2.75,2.75):eye(x,1.9)
    for x in (-4.2,4.2):ell(x,.08,.92,.4,'#d3aab0')
    for y in (-3.65,-4.65):line(-.35,y,.8,y-.10,'#739a9d',.25)
def chick():
    for x in (-2.6,2.6):
        line(x,-5.8,x,-8.5,'#b97342',.58);line(x,-8.5,x+1.45,-8.5,'#b97342',.58)
    ell(0,-1,6.95,6.85,'#e5ad4d');ell(0,.3,6.75,6.6,'#f1cc65')
    ell(-4.4,-2.7,2.95,1.85,'#eab34e')
    path([('M',-.3,5.9),('C',-2.8,8.65,1.0,9.3,.75,6.9),('C',2.45,8.5,4.0,6.6,2.15,5.7),('Z',)],'#f1cc65')
    for x in (-2.4,2.4):eye(x,1.75)
    path([('M',-1.7,-.3),('L',1.7,-.3),('L',.15,-1.85),('Z',)],'#ca6c3e')
    for x in (-3.55,3.55):ell(x,-.35,.86,.46,'#ed9a76')
def sticker(x,y,fn,col,ang=0,sc=1):
    ell(x,y,12.25,12.25,col)
    C.saveState();C.translate(x,y);C.rotate(ang);C.scale(sc,sc);fn();C.restoreState()
# Scale the existing decorative layout to the shared 43 mm playing squares.
begin_compact_art(C)
rect(10,33,190,205,8,'#f8f6ea')
rect(29.5,35.5,151,199,5,'#ffffff')
p=48; x=33; y=39
for row in range(4):
    for col in range(3):
        fill(ROW_FILLS[row][col]);C.rect(x+col*p,y+row*p,p,p,fill=1,stroke=0)
R=random.Random(67)
for row,co in [(0,'#75ae84'),(3,'#6ca8d9')]:
    for j in range(16):
        cx=x+R.uniform(4,140);cy=y+48*row+R.choice([R.uniform(2,7),R.uniform(40,46)])
        ell(cx,cy,R.uniform(.22,.62),.40,co)
for col in (1,2):line(x+col*p,y,x+col*p,y+4*p,'#718f85',.29)
for row in (1,2,3):line(x,y+row*p,x+3*p,y+row*p,'#718f85',.32)
stroke(tea);C.setLineWidth(.48);C.rect(x,y,144,192,stroke=1,fill=0)
for row, color in [(0, GREEN_BASE), (3, BLUE_BASE)]:
    stroke(color); C.setLineWidth(.85)
    C.rect(x,y+row*p,144,48,stroke=1,fill=0)
# Side illustrations live outside the playing field.
sticker(20.3,185,lion,'#f4e6cc',-6,.84)
sticker(189.5,185,elephant,'#e1ecea',7,.88)
sticker(20.3,93,chick,'#faedcd',-5,.90)
sticker(189.5,93,giraffe,'#f5e5cf',6,.87)
for xx,yy,rot,scale in [(18,53,-16,.86),(20,119,40,.9),(19,147,-35,1.0),(18,211,12,.87),(191,53,28,.90),(193,120,-32,1),(190,148,45,.8),(190,211,-14,1)]:
    shrub(xx,yy,rot,scale)
for row in [54,110,133,157,205,225]:
    for xx in (14,195):ell(xx+R.uniform(-1,1),row,.50,.50,'#dfba71')
C.restoreState()
cut_fold_guides(C)
# Editorial header and print marks.
txt('D Ō B U T S U   S H Ō G I',105,279,3.0,'Bold',tea)
txt('Zwierzoszachy',105,261,13.8,'Title')
txt('Łap Lwa',105,249,5.6,'Bold',tea)
for xx,r in [(36,29),(174,-29)]:
    shrub(xx,255,r,1.15)
    ell(xx+4,273,.6,.6,'#dcb479')
line(21,27,189,27,'#c9d4c2',.28)
txt('A4  •  Drukuj w 100% (rozmiar rzeczywisty)',21,18,3.35,'Bold',tea,'left')
txt(f'Pola {CELL} mm • pionki 40 mm • po złożeniu 129 × 86 mm',21,12.5,2.65,'Body',tea,'left')
txt('Wytnij po grubej ramce; zegnij między rzędami 2 i 3.',21,6.5,2.65,'Body',tea,'left')
line(149,17,189,17,tea,.33);line(149,15.8,149,18.2,tea,.33);line(189,15.8,189,18.2,tea,.33)
txt('Kontrola: 40 mm',169,11.8,2.76,'Body',tea)
C.showPage();C.save()

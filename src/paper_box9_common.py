"""Shared artwork and print conventions for both 9×9 paper boxes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from shogi9 import KEYS, NAMES, glyph, face, color_underlay, svg, GREEN, BLUE, CREAM

INK=HexColor('#263b35')
CUT_WIDTH=1.0
FOLD_WIDTH=.18
MARK=4
# Two bare animals on each of four base walls.
ANIMALS=[('lion','giraffe'),('elephant','dog'),('cat','hare'),('boar','chick')]
FONTS=Path('/usr/share/fonts/truetype/dejavu')
for name,f in [('Body','DejaVuSans'),('Bold','DejaVuSans-Bold')]:
    pdfmetrics.registerFont(TTFont(name,str(FONTS/(f+'.ttf'))))

class BoxArt:
    _cache = {}
    def __init__(self,c,folder):
        self.c=c;self.folder=Path(folder)
        self.images={}
        jobs=[]
        for k in KEYS:
            for mode,content,box,size in (
                ('pawn',glyph(k),'-20 -20 40 40',40),
                ('animal',color_underlay(k)+face(k),'-16 -16 32 32',32)):
                key=(k,mode)
                jobs.append((key,svg(content,size,size,box)))
        def raster(job):
            key,source=job
            if source not in self._cache:
                f=self.folder/('-'.join(key)+'.svg');p=f.with_suffix('.png')
                f.write_text(source,encoding='utf-8')
                subprocess.run(['inkscape',str(f),'--export-width=360','--export-filename='+str(p)],check=True,capture_output=True)
                self._cache[source]=p.read_bytes()
            return key,ImageReader(BytesIO(self._cache[source]))
        with ThreadPoolExecutor(max_workers=4) as executor:
            self.images=dict(executor.map(raster,jobs))
    def text(self,x,y,s,size=9,bold=False,center=True):
        c=self.c;c.setFillColor(INK);c.setFont('Bold' if bold else 'Body',size)
        (c.drawCentredString if center else c.drawString)(x*mm,(297-y)*mm,s)
    def cut(self,x,y,w,h):
        c=self.c;c.setStrokeColor(INK);c.setLineWidth(CUT_WIDTH);c.setDash()
        c.rect(x*mm,(297-y-h)*mm,w*mm,h*mm,fill=0,stroke=1)
    def cut_polygon(self,points):
        c=self.c;p=c.beginPath()
        p.moveTo(points[0][0]*mm,(297-points[0][1])*mm)
        for x,y in points[1:]:p.lineTo(x*mm,(297-y)*mm)
        p.close();c.setStrokeColor(INK);c.setLineWidth(CUT_WIDTH);c.setDash();c.drawPath(p,stroke=1,fill=0)
    def fold(self,x,y,x2,y2):
        """Thin solid 4 mm ticks at the ends only; never a full crease."""
        c=self.c;c.setStrokeColor(INK);c.setLineWidth(FOLD_WIDTH);c.setDash()
        length=((x2-x)**2+(y2-y)**2)**.5
        assert length>2*MARK
        dx=(x2-x)/length*MARK;dy=(y2-y)/length*MARK
        for a,b,d,e in ((x,y,x+dx,y+dy),(x2-dx,y2-dy,x2,y2)):
            c.line(a*mm,(297-b)*mm,d*mm,(297-e)*mm)
    def photo(self,k,mode,x,y,size,angle=0):
        c=self.c;c.saveState();c.translate(x*mm,(297-y)*mm);c.rotate(angle)
        c.drawImage(self.images[k,mode],-size*mm/2,-size*mm/2,size*mm,size*mm,mask='auto')
        c.restoreState()
    def wall(self,keys,x,y,w,h,angle=0,vertical=False,branding=None):
        # Isolated colourful animal art, without pawn backgrounds or motion marks.
        for i,k in enumerate(keys):
            if vertical:self.photo(k,'animal',x+w/2,y+h*(.28+.44*i),min(w-5,30),angle)
            else:
                f=(.18+.64*i) if branding else (.28+.44*i)
                self.photo(k,'animal',x+w*f,y+h/2,min(h-5,30),angle)
        if branding:
            c=self.c;c.saveState();c.translate((x+w/2)*mm,(297-y-h/2)*mm);c.rotate(angle)
            c.setFillColor(INK)
            if branding=='game':
                c.setFont('Bold',11);c.drawCentredString(0,-3, '2 graczy  ·  30–60 min')
            else:
                c.setFont('Bold',10);c.drawCentredString(0,4*mm,'Wydrukuj swoją własną kopię')
                url='github.com/korzec/zwierzoszachy'
                c.setFont('Body',9);c.drawCentredString(0,-3*mm,url)
                half=pdfmetrics.stringWidth(url,'Body',9)/2
                c.linkURL('https://'+url,(-half,-3*mm-2,half,-3*mm+9),relative=1,thickness=0)
            c.restoreState()
    def lid(self,x,y,w,h):
        self.text(x+w/2,y+24,'Zwierzoszachy',26,True)
        self.text(x+w/2,y+37,'Łap Lwa • pełna drużyna 9 × 9',13,True)
        size=36
        for i,k in enumerate(KEYS):
            row,col=divmod(i,4);cx=x+w/2+(col-1.5)*43;cy=y+69+row*52
            self.photo(k,'pawn',cx,cy,size)
            self.text(cx,cy+24,NAMES[k],10,True)
        self.text(x+w/2,y+h-25,'2 GRACZY  •  40 PIONKÓW',10,True)
    def paragraph(self,x,y,width,title,s,sz=9.0):
        self.text(x,y,title,9.5,True,False);y+=4.8
        for line in simpleSplit(s,'Body',sz,width*mm):
            self.text(x,y,line,sz,False,False);y+=4.1
        return y+3
    def setup(self,x,y):
        c=self.c;d=8.7
        for r in range(9):
            for j in range(9):
                c.setFillColor(HexColor(BLUE if r<3 else GREEN if r>=6 else CREAM))
                c.setStrokeColor(INK);c.setLineWidth(.35)
                c.rect((x+j*d)*mm,(297-y-(r+1)*d)*mm,d*mm,d*mm,fill=1,stroke=1)
        row=['boar','hare','cat','dog','lion','dog','cat','hare','boar']
        bottom=[row,[None,'giraffe',None,None,None,None,None,'elephant',None],['chick']*9]
        for r,rr in enumerate(bottom):
            for j,k in enumerate(rr):
                if k:
                    self.photo(k,'pawn',x+(j+.5)*d,y+(8-r+.5)*d,d-.45)
                    self.photo(k,'pawn',x+(8-j+.5)*d,y+(r+.5)*d,d-.45,180)
        self.text(x+4.5*d,y+9*d+5,'20 pionków na gracza',8)
    def bottom(self,x,y,w,h,assembly):
        self.text(x+w/2,y+16,'Jak grać?',21,True)
        self.text(x+8,y+27,'Ustawienie startowe',10,True,False)
        self.setup(x+8,y+31)
        bx=x+96;bw=w-104;by=y+27
        for title,s in [
            ('Cel','Daj mata lwu rywala. Nie zostawiaj własnego lwa pod atakiem.'),
            ('Tura','Przesuń pionek lub wystaw wcześniej zbity. Zbijając, zabierz pionek rywala. Tylko zając może przeskakiwać.'),
            ('Promocja','Wchodząc do, wychodząc ze lub poruszając się w 3 ostatnich rzędach, możesz odwrócić pionek z gwiazdką. Kurczak i warchlak muszą awansować na ostatnim rzędzie, a zając na dwóch ostatnich.'),
            ('Zrzutka','Wystaw niepromowany pionek na puste pole, przodem ku rywalowi. Nie blokuj go na stałe. W kolumnie tylko jeden własny niepromowany kurczak; nie matuj jego zrzutką.'),
        ]:by=self.paragraph(bx,by,bw,title,s,8.5)
        # Remaining space under both columns; movement labels use the same pawn art.
        yy=max(y+120,by+2)
        self.text(x+8,yy,'Ruchy pionków',10,True,False);yy+=5
        self.text(x+8,yy,'Czerwona kropka: cel • trójkąt: dowolny zasięg • żółta gwiazdka: promocja.',8.2,False,False)
        yy+=5
        self.text(x+8,yy,'Zając: 2 pola naprzód i 1 w bok; białe kropki pokazują skok. Awans: ruchy psa.',8.2,False,False)
        yy+=5
        self.text(x+8,yy,'Awans: słoń/żyrafa zyskują dodatkowe kroki; kot, warchlak i kurczak chodzą jak pies.',8.2,False,False)
        yy+=5
        self.text(x+8,yy,'Remis zwykle po 4 powtórzeniach; przy ciągłym szachu przegrywa szachujący.',8.2,False,False)
        yy+=8
        self.text(x+8,yy,'Montaż pudełka',9.5,True,False);yy+=5
        for line in simpleSplit(assembly,'Body',8.2,(w-16)*mm):
            self.text(x+8,yy,line,8.2,False,False);yy+=4.3
        yy+=2
        self.control(x+8,yy)
        assert yy+5<y+h,(yy,y+h)
    def control(self,x,y):
        c=self.c;c.setStrokeColor(INK);c.setLineWidth(.5);c.setDash()
        c.line(x*mm,(297-y)*mm,(x+50)*mm,(297-y)*mm)
        for a in (x,x+50):c.line(a*mm,(296-y)*mm,a*mm,(298-y)*mm)
        self.text(x+25,y+4,'Linia kontrolna 50 mm',7)

def preview(pdf,output,pages):
    with TemporaryDirectory() as tmp:
        prefix=Path(tmp)/'page'
        subprocess.run(['pdftoppm','-f','1','-l',str(pages),'-scale-to','730','-png',str(pdf),str(prefix)],check=True)
        ims=[Image.open(f'{prefix}-{i}.png').convert('RGB') for i in range(1,pages+1)]
        out=Image.new('RGB',(sum(im.width for im in ims)+8*pages,ims[0].height+8),'#e1e7e4')
        x=4
        for im in ims:out.paste(im,(x,4));x+=im.width+8
        out.thumbnail((1500,740));output.parent.mkdir(parents=True,exist_ok=True);out.save(output,optimize=True)

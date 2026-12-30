"""Zwierzoszachy 9 × 9: paper board, 40 mm figures, rules and editable two-plate models."""
from pathlib import Path
from collections import Counter
import importlib.util
import json
import math
import os
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from artwork import character, svg

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build'/'shogi9'
P=OUT/'print'; A=OUT/'art'; M=OUT/'models'; E=OUT/'engrave'
for d in (P,A,M,E): d.mkdir(parents=True,exist_ok=True)
CELL=43; DIM=9*CELL; HALF=DIM/2; PIECE=40
INK='#254639'; RED='#a62538'; GREEN='#e2efdc'; BLUE='#dcecf4'; CREAM='#fffaf0'
NAMES={'lion':'Lew','giraffe':'Żyrafa','elephant':'Słoń','dog':'Pies','cat':'Kot','hare':'Zając','boar':'Warchlak','chick':'Kurczak'}
KEYS=list(NAMES)
COUNT={'lion':1,'giraffe':1,'elephant':1,'dog':2,'cat':2,'hare':2,'boar':2,'chick':9}
PROMOTED=('giraffe','elephant','cat','hare','boar','chick')
DIRECTIONS=[(-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1)]
ORTH=[(0,-1),(-1,0),(1,0),(0,1)]
DIAG=[(-1,-1),(1,-1),(-1,1),(1,1)]
GOLD=[(-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(0,1)]
MOVES={'lion':(DIRECTIONS,[]),'giraffe':([],ORTH),'elephant':([],DIAG),'dog':(GOLD,[]),
       'cat':([(-1,-1),(0,-1),(1,-1),(-1,1),(1,1)],[]),'hare':([],[]),'boar':([],[(0,-1)]),'chick':([(0,-1)],[])}
# Original new animal faces, drawn in the same monochrome outlined style as the small game.
NEW={
'dog':'<path d="M-5 -7 Q0 -10 5 -7 L9 -3 Q12 1 9 7 L5 4 Q3 9 0 9 Q-3 9 -5 4 L-9 7 Q-12 1 -9 -3Z"/><path d="M-3 3 Q0 1 3 3 L0 5Z M0 5v1.5 M-3 7Q-1 8 0 6.5Q1 8 3 7"/><circle cx="-3.8" cy="-1.5" r=".7"/><circle cx="3.8" cy="-1.5" r=".7"/>',
'cat':'<path d="M-9 0 L-10 -10 L-3 -6 Q0 -8 3 -6 L10 -10 L9 0 Q11 8 0 9 Q-11 8 -9 0Z M-2 3 L0 4.5 L2 3 M0 4.5v2 M-10 2l-3 -1 M-10 4l-3 1 M10 2l3 -1 M10 4l3 1"/><circle cx="-4" cy="-1" r=".8"/><circle cx="4" cy="-1" r=".8"/>',
'hare':'<path d="M-10.7 5.9 Q-14 6.6 -13.8 3.5 Q-13.5 .9 -10.6 1.6 M-10.5 6.1 Q-13 2.9 -10.1 -.7 Q-7.8 -3.9 -3.2 -2.8 Q-1.3 -4.7 1.3 -5.2 Q-1.4 -9 -2.3 -12.3 Q-2.8 -14  -.6 -13.6 Q2.3 -13 4.6 -6.2 Q4.5 -10.6 6.3 -12.8 Q7.9 -14.2 8.1 -10.8 Q8.5 -7.4 7.2 -4.4 Q9.4 -3.2 10.6 -1.6 L13 -.7 Q14.1 .6 12.2 2.1 L9.9 2.5 Q8.7 4.9 6 5.2 L7.3 8.3 Q8 10.1 6.4 10.4 L3.5 10.4 Q2.8 12 -1.2 12.2 L-8.2 12.2 Q-10.1 11.9 -9.1 10.3 L-5.4 8.8 Q-9.4 8.6 -10.5 6.1 Z M-4.9 8.9 Q-1.6 8.7 -.8 6.1 Q0 2.4 -3 1.2 M4.5 5.9 L4.2 8.5 M9.9 2.5 Q11.1 2.8 12.2 2.1 M.2 -11.2 L2.4 -6.6"/><circle cx="8.1" cy="-1.4" r=".78"/>',
'boar':'<path d="M-8.1 -4.1 L-7.6 -8.2 Q-5 -10.4 -2.8 -6.4 L-.7 -8.5 L1.4 -6.9 L3.8 -8.1 L5.3 -6.6 Q11.1 -6.1 11.4 -1.4 Q13.1 2.1 9.3 5 L8.3 9.4 L5.8 9.4 L5.4 5.5 Q1.2 7.1 -3.3 5.5 L-4.5 9.4 L-7 9.4 L-7.5 4.9 Q-10.5 4.4 -11.5 2 L-14 1.7 L-14 -1.7 L-10.3 -2.5 Q-9.3 -3.5 -8.1 -4.1 Z M-13.9 -1.7 L-13.9 1.7 M-11.1 2.4 L-12.5 4.9 Q-10.7 6.2 -9 3.3 M-7.1 -7 Q-5.8 -7.1 -5 -5.4 M-3.1 5.6 L-2.2 8.6 L-.2 8.6 L.4 6.4 M2.7 6.1 L3.3 8.6 L5.1 8.6 M11.4 -1.4 Q15 -2.2 14.2 -5 Q13.7 -6.5 12.8 -5.6 Q12 -4.6 13.3 -4.5"/><circle cx="-7.1" cy="-1.9" r=".8"/>',
}
def face(k):
    if k not in NEW: return character(k)
    return '<g fill="none" stroke="#181817" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'+NEW[k]+'</g>'

def glyph(k, promoted=False, mode='color'):
    assert not promoted or k in PROMOTED
    move=RED if mode=='color' else '#222222'
    dotfill=move if mode!='paper' else 'none'
    step,slide=MOVES[k] if not promoted else ((DIAG,ORTH) if k=='giraffe' else (ORTH,DIAG) if k=='elephant' else (GOLD,[]))
    scale=.8 if k in ('hare','boar') else .72
    frag=[f'<g transform="scale({scale})">'+face(k)+'</g>']
    if promoted: frag.append('<path d="M7.9 9.8h3.6 M9.7 8v3.6" fill="none" stroke="#222222" stroke-width="1.3" stroke-linecap="round"/>')
    for x,y in step:
        frag.append(f'<circle cx="{x*14.8}" cy="{y*14.8}" r="1.45" fill="{dotfill}" stroke="{move}" stroke-width=".35"/>')
    for x,y in slide:
        # Equilateral triangle: tip faces the sliding direction; no orientation mark.
        ux,uy=x/math.hypot(x,y),y/math.hypot(x,y)
        px,py=-uy,ux
        cx,cy=14.8*x,14.8*y
        side=4.1
        height=side*math.sqrt(3)/2
        tip=(cx+ux*height*2/3,cy+uy*height*2/3)
        base=(cx-ux*height/3,cy-uy*height/3)
        corners=[tip,(base[0]+px*side/2,base[1]+py*side/2),(base[0]-px*side/2,base[1]-py*side/2)]
        points=' '.join(f'{xx:.3f},{yy:.3f}' for xx,yy in corners)
        frag.append(f'<polygon points="{points}" fill="{dotfill}" stroke="{move}" stroke-width=".35" stroke-linejoin="round"/>')
    if k=='hare' and not promoted:
        for x in [-1,1]:
            frag.append(f'<path d="M{x*12.4} -8.7 V-14.7 H{x*16.1}" fill="none" stroke="{move}" stroke-width="1.1" stroke-linecap="round"/><circle cx="{x*16.1}" cy="-14.7" r="1.3" fill="{dotfill}" stroke="{move}" stroke-width=".35"/>')
    return ''.join(frag)

def write_art():
    for k in KEYS:
        for promoted in ([False,True] if k in PROMOTED else [False]):
            key=k+('-plus' if promoted else '')
            for mode,folder in [('color',A),('engrave',E),('paper',OUT/'paper-art')]:
                folder.mkdir(exist_ok=True)
                content=glyph(k,promoted,mode)
                f=folder/(key+'.svg')
                f.write_text(svg(content,40,40,'-20 -20 40 40'))
                if mode!='engrave':
                    subprocess.run(['inkscape',str(f),'--export-width=480','--export-filename='+str(f.with_suffix('.png'))],check=True,capture_output=True)
    with zipfile.ZipFile(A/'grafiki-SVG-PNG.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(A.glob('*')):
            if f.suffix in ('.svg','.png'):z.write(f,f.name)

for font,file in [('D','DejaVuSans.ttf'),('DB','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/'+file))
W,H=A4
def col(x):return HexColor(x)
def txt(c,x,y,s,size=10,b=False,center=False,color=INK):
    c.setFont('DB' if b else 'D',size);c.setFillColor(col(color))
    (c.drawCentredString if center else c.drawString)(x*mm,y*mm,s)
def head(c,title,sub):
    txt(c,12,281,title,21,True);txt(c,12,272,sub,10)
def rect(c,x,y,w,h,fill,stroke=INK,lw=.65):
    c.setFillColor(col(fill));c.setStrokeColor(col(stroke));c.setLineWidth(lw)
    c.rect(x*mm,y*mm,w*mm,h*mm,fill=1,stroke=1)
def draw_board(c,x,y,cell):
    for r in range(9):
        for j in range(9):
            color=GREEN if r<3 else BLUE if r>=6 else CREAM
            rect(c,x+j*cell,y+r*cell,cell,cell,color,lw=.7)
    c.setStrokeColor(col(INK));c.setLineWidth(1.4)
    c.rect(x*mm,y*mm,9*cell*mm,9*cell*mm,stroke=1,fill=0)
    for r in (3,6):
        c.line(x*mm,(y+r*cell)*mm,(x+9*cell)*mm,(y+r*cell)*mm)

def board_pdf():
    c=canvas.Canvas(str(P/'plansza-4xA4.pdf'),pagesize=A4)
    x=(210-HALF)/2;y=(297-HALF)/2
    for number,(ox,oy,label) in enumerate([(0,HALF,'GÓRA LEWA'),(HALF,HALF,'GÓRA PRAWA'),(0,0,'DÓŁ LEWY'),(HALF,0,'DÓŁ PRAWY')],1):
        head(c,'Zwierzoszachy 9 × 9',f'{number}/4  •  {label}  •  Drukuj w skali 100%')
        c.saveState()
        clip=c.beginPath();clip.rect(x*mm,y*mm,HALF*mm,HALF*mm)
        c.clipPath(clip,stroke=0,fill=0)
        draw_board(c,x-ox,y-oy,CELL)
        c.restoreState()
        # Trim: all pages have exactly the same physical bounding box.
        c.setStrokeColor(col(INK));c.setLineWidth(.5);c.setDash(2,2)
        c.rect(x*mm,y*mm,HALF*mm,HALF*mm,stroke=1,fill=0);c.setDash()
        txt(c,105,37,'Wytnij prostokąt i połącz krawędzie taśmą od spodu.',9,center=True)
        txt(c,105,30,'1  2    /    3  4     •     193,5 × 193,5 mm na arkusz',9,True,True)
        c.setLineWidth(.7);c.line(80*mm,20*mm,130*mm,20*mm)
        c.line(80*mm,18*mm,80*mm,22*mm);c.line(130*mm,18*mm,130*mm,22*mm)
        txt(c,105,14,'Linia kontrolna: 50 mm',8,center=True)
        c.showPage()
    c.save()

def image(c,k,p,x,y,size,mode='color',rot=0):
    folder=A if mode=='color' else OUT/'paper-art'
    img=folder/(k+('-plus' if p else '')+'.png')
    c.saveState();c.translate((x+size/2)*mm,(y+size/2)*mm);c.rotate(rot)
    c.drawImage(str(img),-size/2*mm,-size/2*mm,size*mm,size*mm,mask='auto')
    c.restoreState()
army=[k for k in KEYS for i in range(COUNT[k])]
assert len(army)==20
def pawns_pdf():
    c=canvas.Canvas(str(P/'kolorowanka-4xA4.pdf'),pagesize=A4)
    for player in (1,2):
        for back in (False,True):
            head(c,f'Pionki 9 × 9 • gracz {player}',('TYŁY PROMOCJI' if back else 'PRZODY')+'  •  40 × 40 mm  •  Drukuj 100%')
            x,y=25,47
            # Same slot order on separate sheets; cut individually and glue matching backs.
            for i,k in enumerate(army):
                r,j=divmod(i,4);xx=x+j*PIECE;yy=y+(4-r)*PIECE
                rect(c,xx,yy,PIECE,PIECE,'#ffffff',lw=.85)
                if not back or k in PROMOTED:image(c,k,back,xx,yy,PIECE,mode='paper')
                else:txt(c,xx+20,yy+20,'bez promocji',7,center=True)
            txt(c,12,31,'Wytnij po liniach. Przyklej tył tego samego zwierzaka, aby obie ilustracje miały wspólną górę.',8)
            txt(c,12,23,'Puste kropki oznaczają jedno pole; trójkąty – dowolny dystans. Góra rysunku wskazuje przód.',8)
            c.showPage()
    c.save()

def para(c,x,y,s,size=10,width=185,leading=5):
    words=s.split();line=''
    for word in words:
        candidate=(line+' '+word).strip()
        if pdfmetrics.stringWidth(candidate,'D',size)>width*mm:
            txt(c,x,y,line,size);y-=leading;line=word
        else:line=candidate
    if line:txt(c,x,y,line,size);y-=leading
    return y

def setup(c,x,y,cell):
    draw_board(c,x,y,cell)
    row=['boar','hare','cat','dog','lion','dog','cat','hare','boar']
    bottom=[row,[None,'giraffe',None,None,None,None,None,'elephant',None],['chick']*9]
    for r,rr in enumerate(bottom):
        for j,k in enumerate(rr):
            if k:
                image(c,k,False,x+j*cell+.25,y+r*cell+.25,cell-.5)
                image(c,k,False,x+(8-j)*cell+.25,y+(8-r)*cell+.25,cell-.5,rot=180)
def rules_pdf():
    c=canvas.Canvas(str(P/'instrukcja-A4.pdf'),pagesize=A4)
    head(c,'Zwierzoszachy 9 × 9','Pełna drużyna • tradycyjne shōgi • 2 graczy • 20 pionków na osobę')
    setup(c,51,160,12)
    txt(c,105,153,'Ustawienie startowe: widok z góry. Górę rysunków obu drużyn skieruj ku rywalowi.',8,center=True)
    y=143
    for title,s in [
        ('1. Cel','Daj mata lwu rywala: zaatakuj go tak, aby nie miał legalnego ratunku. Nie wolno zostawić własnego lwa pod atakiem. Samo dojście lwa do końca planszy nie wygrywa.'),
        ('2. Tura','Przesuń jedną figurę zgodnie z jej ruchem albo wystaw wcześniej zbitą figurę na puste pole. Na polu rywala zbijasz jego figurę i odkładasz ją obok planszy na swoją stronę.'),
        ('3. Promocja','Gdy ruch zaczyna się lub kończy w trzech ostatnich rzędach (strefa rywala), figurę z tyłem + można odwrócić. Kurczak i warchlak na ostatnim rzędzie oraz zając na dwóch ostatnich muszą awansować. Lew i pies nie awansują.'),
        ('4. Zrzutka','Zbitą figurę wystaw niepromowaną, przodem ku rywalowi. Nie wystawiaj na pole, z którego nie mogłaby nigdy ruszyć. Nie możesz mieć dwóch swoich niepromowanych kurczaków w jednej kolumnie ani dać mata samą zrzutką kurczaka.'),
        ('5. Remis','Czterokrotne powtórzenie identycznej pozycji zwykle kończy grę remisem; przy nieustannym szachu przegrywa szachujący. W profesjonalnym shōgi obowiązują także szczególne zasady impasu.')]:
        txt(c,12,y,title,11,True);y-=6;y=para(c,12,y,s,9.7,185,4.4)-4
    txt(c,12,12,'Inspirowane tradycyjnym shōgi i zwierzęcą wersją opisaną na GamesFanatic.pl.',7)
    c.showPage()
    head(c,'Jak poruszają się zwierzęta?','Kropka = 1 pole • trójkąt = dowolny zasięg • zając = skok • + = promocja')
    desc={
        'lion':'Po jednym polu w każdym kierunku.',
        'giraffe':'Dowolnie w pionie lub poziomie. Po awansie także 1 po skosie.',
        'elephant':'Dowolnie po skosie. Po awansie także 1 prosto.',
        'dog':'1 pole prosto lub po skosie do przodu.',
        'cat':'1 pole po skosie w każdą stronę albo prosto do przodu. Awans: jak pies.',
        'hare':'2 pola naprzód i 1 w bok; może przeskoczyć inne figury. Awans: jak pies.',
        'boar':'Dowolnie prosto do przodu. Awans: jak pies.',
        'chick':'1 pole prosto do przodu (również bicie). Awans: jak pies.'}
    for i,k in enumerate(KEYS):
        yy=240-i*26
        image(c,k,False,12,yy,24)
        if k in PROMOTED:image(c,k,True,37,yy,24)
        txt(c,65,yy+17,f'{NAMES[k]}  × {COUNT[k]} / gracza',11,True)
        para(c,65,yy+10,desc[k],9,132,4.5)
    txt(c,12,26,'Tylko zając przeskakuje. Pozostałe figury nie mogą przechodzić przez inne pionki.',8.5)
    txt(c,12,17,'Źródło zasad: Japan Shogi Association • shogi.or.jp/event/english-pamphlet.pdf',8)
    c.showPage();c.save()

def build_models():
    subprocess.run([sys.executable,str(ROOT/'src/print/contours.py')],cwd=OUT,check=True)
    # Use exactly the same bevel/cutout generator as existing figures.
    (OUT/'pionek.scad').write_text((ROOT/'src/print/pionek.scad').read_text())
    from concurrent.futures import ThreadPoolExecutor
    def render(args):
        k,ink=args
        out=M/(k+('-ink' if ink else '')+'.stl')
        cmd=['openscad','--export-format','binstl','-o',str(out),'-D',f'part="{k}"','-D',f'reverse="{k+"-plus" if k in PROMOTED else ""}"','-D',f'ink_only={str(ink).lower()}',str(OUT/'pionek.scad')]
        log=subprocess.run(cmd,cwd=OUT,capture_output=True,text=True,check=True)
        if 'ERROR' in log.stderr:raise RuntimeError(log.stderr)
        return out
    with ThreadPoolExecutor(max_workers=4) as ex:list(ex.map(render,[(k,i) for k in KEYS for i in (False,True)]))
    spec=importlib.util.spec_from_file_location('pack3mf',ROOT/'tools/pack-3mf.py')
    pack=importlib.util.module_from_spec(spec);spec.loader.exec_module(pack)
    for two in (False,True):
        model=ET.Element('model',{'unit':'millimeter','xml:lang':'pl-PL','xmlns':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'})
        for key,value in {'Application':'BambuStudio-02.09.02.65','BambuStudio:3mfVersion':'1','Title':'Zwierzoszachy 9 × 9 · 20 pionków'}.items():ET.SubElement(model,'metadata',name=key).text=value
        resources=ET.SubElement(model,'resources');build=ET.SubElement(model,'build');cfg=ET.Element('config')
        plate=ET.SubElement(cfg,'plate');pack.meta(plate,'plater_id',1);pack.meta(plate,'plater_name','20 pionków • wydrukuj 2 razy');pack.meta(plate,'locked','false')
        object_id=0; parts={}
        for k in KEYS:
            part_ids=[]
            for ink in ([False,True] if two else [False]):
                verts,tris=pack.read_stl(M/(k+('-ink' if ink else '')+'.stl'),ink=ink)
                object_id+=1;part_ids.append(object_id)
                obj=ET.SubElement(resources,'object',id=str(object_id),type='model',name=NAMES[k])
                mesh=ET.SubElement(obj,'mesh');vs=ET.SubElement(mesh,'vertices');ts=ET.SubElement(mesh,'triangles')
                for v in verts:ET.SubElement(vs,'vertex',dict(zip('xyz',(f'{a:.6f}' for a in v))))
                for t in tris:ET.SubElement(ts,'triangle',dict(zip(('v1','v2','v3'),map(str,t))))
            parts[k]=part_ids
        for i,k in enumerate(army):
            object_id+=1;label=f'{NAMES[k]} {i+1}';obj=ET.SubElement(resources,'object',id=str(object_id),type='model',name=label)
            comps=ET.SubElement(obj,'components')
            for part in parts[k]:ET.SubElement(comps,'component',objectid=str(part))
            r,j=divmod(i,5);x,y=12+j*47,38+r*47
            assert x+40<256 and y+40<256
            ET.SubElement(build,'item',objectid=str(object_id),printable='1',transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
            ob=ET.SubElement(cfg,'object',id=str(object_id));pack.meta(ob,'name',label);pack.meta(ob,'extruder',1)
            for j,part_id in enumerate(parts[k]):
                part=ET.SubElement(ob,'part',id=str(part_id),subtype='normal_part');pack.meta(part,'name',label);pack.meta(part,'extruder',j+1);pack.meta(part,'matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')
            ins=ET.SubElement(plate,'model_instance')
            for key,val in [('object_id',object_id),('instance_id',0),('identify_id',i+1)]:pack.meta(ins,key,val)
        profile=json.loads((ROOT/'src/print'/('a1-petg-hf-2-colours.json' if two else 'a1-petg-hf.json')).read_text())
        out=M/('Pionki-A1-2-kolory.3mf' if two else 'Pionki-A1.3mf')
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('[Content_Types].xml',pack.TYPES);z.writestr('_rels/.rels',pack.RELS)
            z.writestr('3D/3dmodel.model',pack.xml(model));z.writestr('Metadata/project_settings.config',json.dumps(profile,ensure_ascii=False));z.writestr('Metadata/model_settings.config',pack.xml(cfg))
        with zipfile.ZipFile(out) as z:assert z.testzip() is None and not any('gcode' in n.lower() for n in z.namelist())

if __name__=='__main__':
    write_art();board_pdf();pawns_pdf();rules_pdf()
    if '--models' in sys.argv:build_models()



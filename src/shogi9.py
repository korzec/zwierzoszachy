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
from reportlab.lib.colors import HexColor, CMYKColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from artwork import character, svg
from animal_art import PATHS as ANIMAL_PATHS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build'/'shogi9'
P=OUT/'print'; A=OUT/'art'; M=OUT/'models'; E=OUT/'engrave'
for d in (P,A,M,E): d.mkdir(parents=True,exist_ok=True)
CELL=43; DIM=9*CELL; HALF=DIM/2; PIECE=40
INK='#254639'; RED='#a62538'; GREEN='#abd995'; BLUE='#9cceee'; CREAM='#fffaf0'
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
'hare':'<path d="M-6.7 -3.6 Q-10.5 -7.4 -8.9 -11.6 Q-7.8 -14.1 -5.7 -12.4 Q-3.4 -10.4 -2.2 -5.2 Q0 -5.9 2.2 -5.2 Q3.4 -10.4 5.7 -12.4 Q7.8 -14.1 8.9 -11.6 Q10.5 -7.4 6.7 -3.6 Q10.5 -.6 10.1 4.1 Q9.7 9.7 0 10 Q-9.7 9.7 -10.1 4.1 Q-10.5 -.6 -6.7 -3.6Z M-7.1 -10.1 Q-5.7 -8.3 -4.9 -5.3 M7.1 -10.1 Q5.7 -8.3 4.9 -5.3 M0 3.2 V5 M-2.6 5 Q-1.3 6.5 0 5 Q1.3 6.5 2.6 5"/><circle cx="-4.1" cy=".1" r="1.13" fill="#181817" stroke="none"/><circle cx="4.1" cy=".1" r="1.13" fill="#181817" stroke="none"/><path d="M-1.6 2.7 Q0 1.9 1.6 2.7 Q0 4.4 -1.6 2.7Z" fill="#181817" stroke="none"/>',
'boar':'<path d="M-12.7 -1.5 Q-9.3 -1.7 -7.5 -4.2 Q-6.1 -6.3 -3.6 -6.4 Q-4.1 -9.2 -1.4 -8.7 Q.4 -8.3 1.7 -6.4 Q6.5 -7.3 10.1 -4.6 Q13.3 -2.4 12.6 1.7 Q12.3 4.5 9.5 5.4 L8.9 7.8 Q8.5 9 6.5 8.9 L5.6 6.2 Q2.1 7.1 -1.8 6.1 L-2.7 8.5 Q-3.4 9.2 -4.8 8.6 L-5.1 5.8 Q-8.8 5.3 -10.1 4.5 Q-10.8 3.9 -12.9 3.4 Q-14.6 2.6 -14.4 .6 Q-14.4 -1.5 -12.7 -1.5Z M12.8 .7 Q15 -1 13.8 -3 Q13 -4 12.6 -3 M-2.1 -7.1 Q-.6 -6.4 -.5 -5.1 M-10.8 3.6 Q-10.3 4.6 -8.9 3.6 M-.2 -3.1 Q3 -4.1 6.7 -3.5 M.6 -.2 Q4.2 -1.4 7.5 -.8"/><circle cx="-6.4" cy="-1.1" r=".9" fill="#181817" stroke="none"/><circle cx="-12.1" cy=".6" r=".65" fill="#181817" stroke="none"/>',
}
# The three growing animals change appearance on the promoted face.
TUSK='M-11.7 3.1 Q-10.6 1.4 -11.2 -.6 Q-13.1 1.5 -13.1 3.7 Q-12.8 4.4 -11.7 3.1Z'
PROMO_NEW={
'hare':'<path d="M-6.7 -3.6 Q-11 -9.1 -9.9 -15.3 Q-9.3 -18 -6.7 -16.6 Q-3.8 -14 -2.2 -5.2 Q0 -5.9 2.2 -5.2 Q3.8 -14 6.7 -16.6 Q9.3 -18 9.9 -15.3 Q11 -9.1 6.7 -3.6 Q10.5 -.6 10.1 4.1 Q9.7 9.7 0 10 Q-9.7 9.7 -10.1 4.1 Q-10.5 -.6 -6.7 -3.6Z M-8.1 -14.3 Q-6.5 -11 -4.9 -5.3 M8.1 -14.3 Q6.5 -11 4.9 -5.3 M0 3.2 V5 M-2.6 5 Q-1.3 6.5 0 5 Q1.3 6.5 2.6 5"/><circle cx="-4.1" cy=".1" r="1.13" fill="#181817" stroke="none"/><circle cx="4.1" cy=".1" r="1.13" fill="#181817" stroke="none"/><path d="M-1.6 2.7 Q0 1.9 1.6 2.7 Q0 4.4 -1.6 2.7Z" fill="#181817" stroke="none"/>',
'boar':'<path d="M-13.1 -1.8 Q-10.5 -2.4 -8.4 -4.9 Q-6.4 -6.4 -4.1 -6.6 Q-4.5 -10.4 -1.2 -9.4 Q.8 -8.8 1.7 -6.9 L3.5 -8.2 L6.1 -6.6 Q10.3 -6.8 12.3 -3.3 Q14.2 .2 11.2 4.6 L9 5.5 L8.8 8.7 H6.1 L5.6 6 Q2.1 7.2 -2.1 6.2 L-3.3 8.6 H-5.9 L-6.1 5.7 Q-9.4 5.4 -10.8 4.7 Q-12.6 4.6 -14 3.1 Q-15.4 1.5 -14.9 -.1 Q-14.7 -1.6 -13.1 -1.8Z M12.4 -.1 Q14.7 -1.1 13.8 -3.4 M-2.6 -8 Q-1.2 -7.6 -.7 -5.7"/><circle cx="-6.8" cy="-1.8" r=".98" fill="#181817" stroke="none"/><circle cx="-12.6" cy=".3" r=".7" fill="#181817" stroke="none"/>',
}
def face(k,promoted=False,mode='color'):
    if promoted and k=='chick':return character('hen')
    art=PROMO_NEW.get(k) if promoted else None
    if art is None:art=NEW.get(k)
    if art is None:return character(k)
    rendered='<g fill="none" stroke="#181817" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'+art+'</g>'
    if k=='boar' and promoted:
        tusk_fill='#fff4d7' if mode=='color' else 'none'
        rendered+=f'<path d="{TUSK}" fill="{tusk_fill}" stroke="#181817" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round"/>'
    return rendered

# Palette inspired by the photographed 9x9 game: the background families
# distinguish king, generals, sliders, knight/lance and pawns.
PALETTE={
    'lion':('#ee9caa','#f9d34f'),
    'dog':('#f4b36b','#f8d879'),
    'cat':('#f4b36b','#f9da78'),
    'elephant':('#bca1d8','#e6e4ea'),
    'giraffe':('#bca1d8','#f9d34c'),
    'boar':('#89cee2','#f2ab62'),
    'hare':('#89cee2','#f1b9d3'),
    'chick':('#c9dc7a','#f7d43d'),
}
YELLOW='#ffda35'

def color_underlay(k,promoted=False):
    tint=PALETTE[k][1]
    if promoted and k=='chick':
        outline=ANIMAL_PATHS['hen'].split('Z',1)[0]+'Z'
        return f'<path d="{outline}" fill="#ffffff"/><path d="M-1.0 -10.3 L.2 -11.7 L1.8 -10.1 L3.1 -11.6 L4.8 -9.8 L5.5 -10 L5.6 -7.9 Q2.4 -8.6 -1 -7.8Z" fill="#d95b49"/>'
    if promoted and k in PROMO_NEW:
        outline=PROMO_NEW[k].split('d="',1)[1].split('Z',1)[0]+'Z'
        if k=='boar':return f'<path d="{outline}" fill="#c58e59"/>'
        return f'<path d="{outline}" fill="{tint}"/>'
    if k in NEW:
        # The first closed outline is the same path as the visible linework.
        outline=NEW[k].split('d="',1)[1].split('Z',1)[0]+'Z'
        return f'<path d="{outline}" fill="{tint}"/>'
    if k in ('lion','chick'):
        outline=ANIMAL_PATHS[k].split('Z',1)[0]+'Z'
        base=f'<path d="{outline}" fill="{tint if k=="chick" else "#e6a847"}"/>'
        if k=='lion':base+='<circle cx="0" cy="0" r="8.5" fill="#f9d34f"/>'
        return base
    if k=='giraffe':
        return '<g transform="scale(-1 1)" fill="'+tint+'"><path d="M-4.5 -4.28 Q-1.72 -6.9 1.94 -6.45 Q4.4 -6.17 5.65 -4.42 Q6.55 -3.07 6.72 -1.42 Q10.28 -1.45 11.07 .17 Q11.87 1.9 10.14 2.95 Q8.49 3.94 4.36 3.35 Q3.77 3.95 3.08 4.25 L2.87 10.53 H-4.6 L-4.45 2.16 Q-6.22 .63 -5.85 -2.4 Z"/><path d="M-4.5 -4.28 L-8.08 -6.03 L-11.32 -6.22 L-9.94 -3.75 L-7.84 -2.91 L-5.87 -3.21 Z M5.65 -4.42 L8.27 -6.36 L10.5 -6.5 L9.7 -4.54 L6.57 -3.33Z"/></g>'
    if k=='elephant':
        return '<g transform="scale(-1 1)" fill="'+tint+'"><path d="M-6.1 -6.5 L-9.4 -8 L-11.9 -6.2 L-12.5 -3.2 L-11.3 .8 L-9.45 2.45 L-7.9 1.4Z"/><path d="M4.6 -6.15 Q1.55 -8.65 -2.05 -8.05 Q-5.8 -7.55 -7.55 -4.5 Q-8.47 -2.75 -8.05 -.55 L-8.07 3.75 Q-8.13 5.63 -9.61 5.72 Q-11.01 5.77 -11.42 4.27 Q-13.35 4.45 -13.1 6.46 Q-12.64 9.02 -9.92 9.52 Q-6.69 10.1 -5.33 7.65 Q-4.48 6.1 -4.67 3.76 Q-1.6 5.35 1.45 3.86 Q3.01 3.1 3.66 1.9Z"/><path d="M2.8 -4.7 Q4.56 -7.27 8.44 -8.04 L11.38 -6.57 L12.34 -3.34 L11.65 .69 L9.52 4.18 L6.44 5.18 L4.27 3.82 Q3.07 2.8 2.76 .99Z"/></g>'
    return ''

def promotion_star(mode):
    cx,cy=9.7,9.8
    points=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5
        r=2.5 if i%2==0 else 1.14
        points.append(f'{cx+r*math.cos(a):.3f},{cy+r*math.sin(a):.3f}')
    fill=YELLOW if mode=='color' else 'none' if mode=='paper' else '#222222'
    stroke='#6f561b' if mode=='color' else '#222222'
    return f'<polygon points="{" ".join(points)}" fill="{fill}" stroke="{stroke}" stroke-width=".35" stroke-linejoin="round"/>'

def glyph(k, promoted=False, mode='color'):
    assert not promoted or k in PROMOTED
    move=RED if mode=='color' else '#222222'
    dotfill=move if mode!='paper' else 'none'
    step,slide=MOVES[k] if not promoted else ((DIAG,ORTH) if k=='giraffe' else (ORTH,DIAG) if k=='elephant' else (GOLD,[]))
    scale=.8 if k=='boar' else .72
    frag=[]
    if mode=='color':frag.append(f'<rect x="-20" y="-20" width="40" height="40" fill="{PALETTE[k][0]}"/>')
    frag.append(f'<g transform="scale({scale})">'+(color_underlay(k,promoted) if mode=='color' else '')+face(k,promoted,mode)+'</g>')
    if promoted: frag.append(promotion_star(mode))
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
            # Paper color-in version: all four circles match the other figures.
            if mode=='paper':
                for xx,y in [(x*12.4,-7.9),(x*12.4,-11.4),(x*12.4,-14.9),(x*16.1,-14.9)]:
                    frag.append(f'<circle cx="{xx}" cy="{y}" r="1.45" fill="none" stroke="{move}" stroke-width=".35"/>')
                continue
            # Three equal-size guide dots; the solid outer dot is the landing square.
            for y in (-8.4,-11.65,-14.9):
                if mode=='color':
                    frag.append(f'<circle cx="{x*12.4}" cy="{y}" r="1.475" fill="#ffffff" stroke="none"/>')
                else:
                    frag.append(f'<circle cx="{x*12.4}" cy="{y}" r="1.1" fill="none" stroke="{move}" stroke-width=".75"/>')
            frag.append(f'<circle cx="{x*16.1}" cy="-14.9" r="1.475" fill="{move}" stroke="none"/>')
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
def link(c,x,y,label,url,size=8):
    txt(c,x,y,label,size,color='#155a9c')
    width=pdfmetrics.stringWidth(label,'D',size)
    c.setStrokeColor(col('#155a9c'));c.setLineWidth(.45)
    c.line(x*mm,y*mm-1,x*mm+width,y*mm-1)
    c.linkURL(url,(x*mm,y*mm-2,x*mm+width,y*mm+size),relative=0,thickness=0)
    return x+width/mm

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

def board_sections_pdf(low_ink=False):
    """Nine 129 x 129 mm tiles; every join is a grid line and a folding hinge."""
    tile=3*CELL
    assert tile==129 and 2*tile+12+19<=297
    filename='plansza-5xA4-5proc.pdf' if low_ink else 'plansza-5xA4.pdf'
    c=canvas.Canvas(str(P/filename),pagesize=A4,invariant=True)
    c.setTitle('Zwierzoszachy 9 × 9 – plansza w sekcjach 3 × 3'+(' – 5% koloru' if low_ink else ''))
    # Exactly 5% total process-color coverage per field; no black in fills.
    palette=(CMYKColor(.04,.01,0,0), CMYKColor(0,0,.05,0),
             CMYKColor(.025,0,.025,0)) if low_ink else (BLUE,CREAM,GREEN)
    stroke=CMYKColor(0,0,0,1) if low_ink else col(INK)
    def section_rect(x,y,w,h,color,lw):
        c.setFillColor(color if low_ink else col(color))
        c.setStrokeColor(stroke);c.setLineWidth(lw)
        c.rect(x*mm,y*mm,w*mm,h*mm,stroke=1,fill=1)
    # Pair the upper and middle tiles of each column, then the bottom row.
    pages=[[(0,j),(1,j)] for j in range(3)]+[[(2,0),(2,1)],[(2,2)]]
    x=(210-tile)/2
    positions=(150,9)
    for n,tiles in enumerate(pages,1):
        txt(c,105,290,f'Zwierzoszachy 9 × 9  •  {n}/5  •  Drukuj 100%'+('  •  5% koloru' if low_ink else ''),11,True,True)
        for (row,j),y in zip(tiles,positions):
            label=f'{chr(65+row)}{j+1}'
            txt(c,105,y+tile+3,f'Sekcja {label}  •  129 × 129 mm',9,True,True)
            color=palette[row]
            for r in range(3):
                for k in range(3):
                    section_rect(x+k*CELL,y+r*CELL,CELL,CELL,color,lw=.7)
            # This continuous perimeter is the cut line.
            c.setStrokeColor(stroke);c.setLineWidth(1.4)
            c.rect(x*mm,y*mm,tile*mm,tile*mm,stroke=1,fill=0)
        # Scale check on every page, within the side margin.
        c.setStrokeColor(col(INK));c.setLineWidth(.6)
        c.line(21*mm,20*mm,21*mm,70*mm)
        for y in (20,70):c.line(19*mm,y*mm,23*mm,y*mm)
        c.saveState();c.translate(16*mm,45*mm);c.rotate(90)
        txt(c,0,0,'Linia kontrolna: 50 mm',7,center=True);c.restoreState()
        if n==5:
            txt(c,105,136,'Jak połączyć i złożyć planszę',13,True,True)
            d=23;dx=(210-3*d)/2;dy=53
            for r in range(3):
                for j in range(3):
                    xx=dx+j*d;yy=dy+(2-r)*d
                    section_rect(xx,yy,d,d,palette[r],lw=1)
                    txt(c,xx+d/2,yy+d/2-1.5,f'{chr(65+r)}{j+1}',11,True,True)
            txt(c,105,44,'Wytnij 9 sekcji. Ułóż jak na schemacie.',9,center=True)
            txt(c,105,38,'Połącz krawędzie elastyczną taśmą od spodu.',9,center=True)
            txt(c,105,32,'Złóż boczne kolumny i skrajne rzędy do środka.',9,center=True)
            txt(c,105,25,'Po rozłożeniu: 387 × 387 mm  •  po złożeniu: 129 × 129 mm',8,center=True)
            txt(c,105,17,'Pola: 43 × 43 mm  •  pasuje do pudełka 2 × A4',8,True,True)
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
def pawns_pdf(mode='paper'):
    filename='pionki-kolor-4xA4.pdf' if mode=='color' else 'kolorowanka-4xA4.pdf'
    c=canvas.Canvas(str(P/filename),pagesize=A4)
    for player in (1,2):
        for back in (False,True):
            head(c,f'Pionki 9 × 9 • gracz {player}',('TYŁY PROMOCJI' if back else 'PRZODY')+(' • KOLOR' if mode=='color' else ' • KOLOROWANKA')+'  •  40 × 40 mm  •  Drukuj 100%')
            x,y=25,47
            # Same slot order on separate sheets; cut individually and glue matching backs.
            for i,k in enumerate(army):
                r,j=divmod(i,4);xx=x+j*PIECE;yy=y+(4-r)*PIECE
                rect(c,xx,yy,PIECE,PIECE,'#ffffff',lw=.85)
                if not back or k in PROMOTED:image(c,k,back,xx+.25,yy+.25,PIECE-.5,mode=mode)
                else:txt(c,xx+20,yy+20,'bez promocji',7,center=True)
            txt(c,12,31,'Wytnij po liniach. Przyklej tył z tej samej pozycji na drugim arkuszu; zachowaj wspólną górę rysunków.',8)
            txt(c,12,23,'Kropka: 1 pole. Trójkąt: dowolny zasięg. Gwiazdka: promocja. Góra rysunku wskazuje przód.',8)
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
        ('3. Promocja','Gdy ruch zaczyna się lub kończy w trzech ostatnich rzędach (strefa rywala), figurę z gwiazdką na odwrocie można odwrócić. Kurczak i warchlak na ostatnim rzędzie oraz zając na dwóch ostatnich muszą awansować. Lew i pies nie awansują.'),
        ('4. Zrzutka','Zbitą figurę wystaw niepromowaną, przodem ku rywalowi. Nie wystawiaj na pole, z którego nie mogłaby nigdy ruszyć. Nie możesz mieć dwóch swoich niepromowanych kurczaków w jednej kolumnie ani dać mata samą zrzutką kurczaka.'),
        ('5. Remis','Czterokrotne powtórzenie identycznej pozycji zwykle kończy grę remisem; przy nieustannym szachu przegrywa szachujący. W profesjonalnym shōgi obowiązują także szczególne zasady impasu.')]:
        txt(c,12,y,title,11,True);y-=6;y=para(c,12,y,s,9.7,185,4.4)-4
    txt(c,12,12,'Inspiracja:',7)
    end=link(c,26,12,'Złapmy Lwa! Pełna drużyna – GamesFanatic.pl','https://www.gamesfanatic.pl/2019/07/01/zlapmy-lwa-pelna-druzyna-shogi-dla-europejczyka/',7)
    link(c,end+3,12,'kopia','https://web.archive.org/web/20261230223500/https://www.gamesfanatic.pl/2019/07/01/zlapmy-lwa-pelna-druzyna-shogi-dla-europejczyka/',7)
    c.showPage()
    head(c,'Jak poruszają się zwierzęta?','Czerwona kropka = cel • trójkąt = dowolny zasięg • gwiazdka = promocja')
    desc={
        'lion':'Po jednym polu w każdym kierunku.',
        'giraffe':'Dowolnie w pionie lub poziomie. Po awansie także 1 po skosie.',
        'elephant':'Dowolnie po skosie. Po awansie także 1 prosto.',
        'dog':'1 pole prosto lub po skosie do przodu.',
        'cat':'1 pole po skosie w każdą stronę albo prosto do przodu. Awans: jak pies.',
        'hare':'Białe kropki pokazują skok do czerwonej: 2 pola naprzód i 1 w bok. Awans: dłuższe uszy, ruchy psa.',
        'boar':'Dowolnie prosto do przodu. Awans: dzik z kłem, ruchy psa.',
        'chick':'1 pole prosto do przodu (również bicie). Awans: kura, ruchy psa.'}
    for i,k in enumerate(KEYS):
        yy=240-i*26
        image(c,k,False,12,yy,24)
        if k in PROMOTED:image(c,k,True,37,yy,24)
        txt(c,65,yy+17,f'{NAMES[k]}  × {COUNT[k]} / gracza',11,True)
        para(c,65,yy+10,desc[k],9,132,4.5)
    txt(c,12,26,'Tylko zając przeskakuje. Pozostałe figury nie mogą przechodzić przez inne pionki.',8.5)
    txt(c,12,17,'Źródło zasad:',8)
    end=link(c,34,17,'Oryginalna instrukcja Dobutsu Shogi 9×9 (PDF, EN)','https://shogi.cz/wp-content/uploads/shogidobutsuEN.pdf',8)
    link(c,end+3,17,'kopia','https://web.archive.org/web/20261231005148/https://shogi.cz/wp-content/uploads/shogidobutsuEN.pdf',8)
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
    write_art();board_pdf();board_sections_pdf();board_sections_pdf(low_ink=True);pawns_pdf();pawns_pdf('color');rules_pdf()
    if '--models' in sys.argv:build_models()








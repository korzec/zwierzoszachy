from pathlib import Path
import math, re, xml.etree.ElementTree as ET
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED
from holiday_art import draw, moves
from animal_art import PATHS as ANIMAL_PATHS
from solar_art import SOLAR_DRAW
P=Path(__file__).resolve().parents[1]/'build'

# Approved, original SVGs; pass the interior strokes through without scaling or skewing.
APPROVED_ART = {k: (Path(__file__).parent / "layout" / "zwierzaki" / filename).read_text(encoding="utf-8").split("</title>", 1)[1].rsplit("</svg>", 1)[0].strip()
                for k, filename in {"elephant": "slon.svg", "giraffe": "zyrafa.svg"}.items()}
# Explicit human-facing profiles: giraffe looks left, elephant right; both face the centre in the starting row.
for a,b in [('lion','santa'),('giraffe','reindeer'),('elephant','elf'),('chick','gift'),('hen','star')]: moves[a]=moves[b]
draw.update(SOLAR_DRAW)
for new, original in zip(SOLAR_DRAW, ('santa', 'reindeer', 'elf', 'gift', 'star')):
    moves[new] = moves[original]
titles = {'Lap-Lwa': 'Łap Lwa', 'Lap-Mikolaja': 'Łap Mikołaja', 'Uklad-Sloneczny': 'Układ Słoneczny'}
promotion = {'Lap-Lwa': 'Przyklej kurę z tyłu kurczaka.', 'Lap-Mikolaja': 'Przyklej gwiazdkę z tyłu prezentu.',
             'Uklad-Sloneczny': 'Przyklej Księżyc z tyłu Rakiety.'}
sets={'Lap-Lwa':['lion','giraffe','elephant','chick','hen'],'Lap-Mikolaja':['santa','reindeer','elf','gift','star'],
      'Uklad-Sloneczny': list(SOLAR_DRAW)}
names=dict(zip(['lion','giraffe','elephant','chick','hen','santa','reindeer','elf','gift','star'],['Lew','Żyrafa','Słoń','Kurczak','Kura','Mikołaj','Renifer','Elf','Prezent','Gwiazdka']))
files=dict(zip(names,['Lew','Zyrafa','Slon','Kurczak','Kura','Mikolaj','Renifer','Elf','Prezent','Gwiazdka']))
tints=dict(zip(names,['#F7D89C','#FBE3AA','#CDE6E9','#FAE9AC','#F2D1B9','#F3D0C7','#E8CFAB','#D0E6D0','#F3D2D1','#F7E5A8']))
names.update(zip(SOLAR_DRAW, ('Słońce', 'Merkury', 'Wenus', 'Rakieta', 'Księżyc')))
files.update(zip(SOLAR_DRAW, ('Slonce', 'Merkury', 'Wenus', 'Rakieta', 'Ksiezyc')))
tints.update(zip(SOLAR_DRAW, ('#FCE0A2', '#D6E4F2', '#F3D0C1', '#C9E9E7', '#E4DCF4')))
red='#B61F31'; ink='#242C2A'
def svg(content,w=40,h=40,view=None):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="{view or f"0 0 {w} {h}"}">{content}</svg>'
def character(k,mode='color'):
    fg=ink if mode=='color' else '#202020' if mode=='paper' else '#000000'
    if k in APPROVED_ART:
        face=APPROVED_ART[k]
    elif k in ANIMAL_PATHS:
        face=f'<path d="{ANIMAL_PATHS[k]}" fill="{fg}" fill-rule="evenodd"/>'
    else:
        face=f'<g transform="scale(.85)" stroke="{fg}" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round" fill="none">{draw[k]}</g>'
    return face
def glyph(k,mode='color'):
    face=character(k,mode)
    step=15.15 if k in ANIMAL_PATHS else 14.45
    for dx,dy in moves[k]:
        f=red if mode=='color' else 'none' if mode=='paper' else '#000000'
        sc=' stroke="#202020" stroke-width=".34"' if mode=='paper' else ''
        face+=f'<circle cx="{dx*step}" cy="{dy*step}" r="1.48" fill="{f}"{sc}/>'
    return face
def tile(k,mode,x=20,y=20):
    paper=mode=='paper'
    fill='none' if paper else tints[k]
    dash=' stroke-dasharray="1.38 .91"' if paper else ''
    sz=40 if paper else 39.6
    return f'<g transform="translate({x} {y})"><rect x="{-sz/2}" y="{-sz/2}" width="{sz}" height="{sz}" rx="3" fill="{fill}" stroke="{ink}" stroke-width=".38"{dash}/>{glyph(k,mode)}</g>'
def line(x,y,x2,y2):
    return f'<path d="M{x} {y}H{x2}" stroke="#777" stroke-width=".32"/>' if y==y2 else f'<path d="M{x} {y}V{y2}" stroke="#777" stroke-width=".32"/>'
def text(s,x,y,size=3.5,b=False,centre=False,serif=False):
    return f'<text x="{x}" y="{y}" text-anchor="{"middle" if centre else "start"}" font-size="{size}" font-weight="{"bold" if b else "normal"}" font-family="DejaVu {"Serif" if serif else "Sans"}" fill="#222222">{s}</text>'
def paper(variant,keys):
    h = titles[variant]
    stuff = [text('WYTNIJ I ZAGRAJ  /  KOLOROWANKA',13,12,3.05,True),
             text('Zwierzoszachy',13,25,10,True,serif=True),text(h,13,34,5,True)]
    # A rectangle of ten 40 mm faces needs only three vertical and six
    # horizontal straight cutting guides, including the outer perimeter.
    # No rounded corners, spaces, or duplicated shared edges.
    x, y, cell = 65, 47, 40
    for col in range(2):
        cx = x + (col+.5)*cell
        stuff.append(text(f'GRACZ {col+1}',cx,y-4,3.4,True,True))
        for row,k in enumerate(keys):
            cy = y + (row+.5)*cell
            stuff.append(f'<g transform="translate({cx} {cy})">{glyph(k,"paper")}</g>')
    for row,k in enumerate(keys):
        cy = y + (row+.5)*cell
        stuff.append(text(names[k],15,cy+1,3.6,True))
    stuff.append(text('TYŁ',150,y+4.5*cell+1,3.2,True))
    grid = ' '.join(
        [f'M{x+c*cell} {y}V{y+5*cell}' for c in range(3)] +
        [f'M{x} {y+r*cell}H{x+2*cell}' for r in range(6)]
    )
    stuff.append(f'<path d="{grid}" fill="none" stroke="{ink}" stroke-width=".9" stroke-linecap="square"/>')
    stuff.extend((
        text(promotion[variant],13,255,3.35,True),
        text('Pokoloruj zestawy na różne kolory, a kółka kierunku na czerwono.',13,262,3.2),
        text('Wycinaj środkiem grubych, ciągłych linii.',13,269,3.2),
        text('A4  •  DRUKUJ W SKALI 100%  •  PIONKI 40 × 40 MM',13,278,3.3,True),
        text('Wyłącz dopasowanie do strony.',13,285,3.2)))
    return svg(''.join(stuff),210,297)
if __name__=='__main__':
    for dirname in ('assets','engrave','deliver'):
        (P/dirname).mkdir(exist_ok=True)
    for variant,keys in sets.items():
        out=P/'assets'/variant
        out.mkdir(exist_ok=True)
        for k in keys:
            g=svg(tile(k,'color'))
            (out/(files[k]+'.svg')).write_text(g)
            subprocess.run(["inkscape",str(out/(files[k]+".svg")),"--export-width=480","--export-filename="+str(out/(files[k]+".png"))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            (P/'engrave'/f'{k}.svg').write_text(svg(glyph(k,'engrave'),40,40,'-20 -20 40 40'))
        pp=P/f'{variant}-kolorowanka.svg';pp.write_text(paper(variant,keys))
        with ZipFile(P/'deliver'/f'Zwierzoszachy-{variant}-grafiki-SVG-PNG.zip','w',ZIP_DEFLATED) as z:
            for f in sorted(out.iterdir()):z.write(f,f.name)
            z.writestr('Czytaj.txt','Osobny pionek w SVG i PNG. Kropki w kolorze czerwonym pokazują ruch. Promocja: '+promotion[variant])

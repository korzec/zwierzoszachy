from pathlib import Path
import math, re, xml.etree.ElementTree as ET
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED
from holiday_art import draw, moves
P=Path(__file__).resolve().parents[1]/'build'
draw.update({
'lion': '<path d="M0 -12 Q2 -14 4 -11 Q7 -13 8 -10 Q12 -10 11 -7 Q14 -6 12 -3 Q15 0 12 3 Q14 6 11 7 Q12 11 8 10 Q7 14 4 11 Q2 14 0 12 Q-2 14 -4 11 Q-7 14 -8 10 Q-12 11 -11 7 Q-14 6 -12 3 Q-15 0 -12 -3 Q-14 -6 -11 -7 Q-12 -10 -8 -10 Q-7 -13 -4 -11 Q-2 -14 0 -12Z"/><circle cx="-5.4" cy="-6.9" r="2.1"/><circle cx="5.4" cy="-6.9" r="2.1"/><path d="M-4 -1.6h.5 M3.5 -1.6h.5 M-1.6 1.1 H1.6 L0 2.45 Z M0 2.5 V4.6 M-4 4.7 Q-2 6.3 0 4.6 Q2 6.3 4 4.7" />',
'giraffe': '<path d="M-4 11.6 L-4 2.7 Q-6 1.3 -5 -3 Q-8 -3 -9 -6 Q-5 -7 -3 -5 L-1.5 -5.7 L-1.5 -10 Q-3 -10 -3 -11 Q-3 -12 .2 -12 Q2.5 -12 2.5 -11 Q2.5 -10 .8 -10 L.8 -6 Q5 -6 6.4 -1.5 Q10 -1.5 10 1.4 Q10 4 6 4 H2 L2 11.6Z M5 1.8 H8 M2.8 -2.7h.5"/><path d="M-2.8 3.8 l1.55 -.6 .65 1.65 -1.6 .8 Z M.2 7.3 l1.4 .3 -.4 1.85 -1.65 -.4 Z"/>',
'elephant': '<path d="M5 -7 Q11 -8 12 -2 Q13 4 9 6 Q7 7 5 5 Q2 8 -2.6 5.3 L-3.2 8.5 Q-4.1 11.3 -7.8 10.1 Q-11.4 9 -11.2 6 Q-10.9 4.2 -9.5 4.6 Q-8.3 4.85 -8.7 6.2 Q-9 7.2 -7.35 7.2 Q-6.1 7.2 -6.2 5.1 L-6.6 1.9 Q-8 -1.5 -5.3 -5.1 Q-1 -9 5 -7Z M5 -5.4 Q.25 -7 -1.4 -2 Q-2.2 1.4 1.4 3.6 M-4.4 -1.25 h.55"/>',
'chick': '<path d="M6.4 -4.7 L11 -2.7 6.7 -.6 M-8.2 1.2 Q-11.5 -1.3 -11 -4 Q-7.5 -3.2 -6.5 -3.6 Q-5 -8.9 .3 -8.8 Q5.6 -8.7 7 -2.7 Q8.1 3.2 3.9 6.8 Q0 10 -5 7.6 Q-8.5 6 -8.2 1.2Z M-5.8 2.3 Q-2.2 1.6 1 4.2 Q-2.8 7.8 -5.8 2.3Z M-4.7 8.4 V11.5 H-2.7 M.55 8.5 V11.5 H2.5 M2.7 -4.1h.55"/>',
'hen': '<path d="M6.4 -4 L11 -2.2 6.7 -.6 M-8.2 1.2 Q-12 .2 -12 -4.9 Q-10.25 -3.9 -8.65 -4.2 L-9.75 -7.6 Q-6.5 -6.25 -5.8 -4.2 Q-4 -8.5 -.2 -8.1 Q5.6 -8.4 7 -2.7 Q8.1 3.2 3.9 6.8 Q0 10 -5 7.6 Q-8.5 6 -8.2 1.2Z M-2.6 -8 Q-3.7 -11.9 -1.1 -11.5 Q.2 -11.5 .55 -9.7 Q1 -12.8 3 -11.9 Q4.5 -11.1 3.95 -8.9 Q6 -10.6 7 -8.9 Q7.8 -7.1 5 -6.2 M-5.8 2.3 Q-2.2 1.6 1 4.2 Q-2.8 7.8 -5.8 2.3Z M-4.7 8.4 V11.5 H-2.7 M.55 8.5 V11.5 H2.5 M2.7 -4.1h.55"/>'
})
# Explicit human-facing profiles: giraffe's muzzle reaches +X; the elephant's trunk curls to -X.
for a,b in [('lion','santa'),('giraffe','reindeer'),('elephant','elf'),('chick','gift'),('hen','star')]: moves[a]=moves[b]
sets={'Lap-Lwa':['lion','giraffe','elephant','chick','hen'],'Lap-Mikolaja':['santa','reindeer','elf','gift','star']}
names=dict(zip(['lion','giraffe','elephant','chick','hen','santa','reindeer','elf','gift','star'],['Lew','Żyrafa','Słoń','Kurczak','Kura','Mikołaj','Renifer','Elf','Prezent','Gwiazdka']))
files=dict(zip(names,['Lew','Zyrafa','Slon','Kurczak','Kura','Mikolaj','Renifer','Elf','Prezent','Gwiazdka']))
tints=dict(zip(names,['#F7D89C','#FBE3AA','#CDE6E9','#FAE9AC','#F2D1B9','#F3D0C7','#E8CFAB','#D0E6D0','#F3D2D1','#F7E5A8']))
red='#B61F31'; ink='#242C2A'
def svg(content,w=40,h=40,view=None):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="{view or f"0 0 {w} {h}"}">{content}</svg>'
def glyph(k,mode='color'):
    fg=ink if mode=='color' else '#202020' if mode=='paper' else '#000000'
    face=f'<g transform="scale(.85)" stroke="{fg}" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round" fill="none">{draw[k]}</g>'
    # Direction of forward is explicitly marked by the separate top chevron on every physical piece.
    face+=f'<path d="M-1.5 -17.25 L0 -18.43 L1.5 -17.25" fill="none" stroke="{fg}" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/>'
    for dx,dy in moves[k]:
        f=red if mode=='color' else 'none' if mode=='paper' else '#000000'
        sc=' stroke="#202020" stroke-width=".34"' if mode=='paper' else ''
        face+=f'<circle cx="{dx*14.45}" cy="{dy*14.45}" r="1.48" fill="{f}"{sc}/>'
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
    h='Łap Lwa' if variant=='Lap-Lwa' else 'Łap Mikołaja'
    animal=variant=='Lap-Lwa'
    stuff=[text('WYTNIJ I ZAGRAJ  /  KOLOROWANKA',13,15,3.05,True), text('Zwierzoszachy',13,28,10,True,serif=True),text(h,13,37,5,True),line(13,44,197,44)]
    for i,y in enumerate((77,140),1):
        stuff.append(text(f'GRACZ {i}',13,y-23,3.4,True))
        for x,k in zip((33,81,129,177),keys[:4]):
            stuff.extend((tile(k,'paper',x,y),text(names[k],x,y+25.8,3.5,True,True)))
    stuff.extend((line(13,175,197,175),text('DWUSTRONNY PIONEK',13,187,3.2,True),
        text('Przyklej kurę z tyłu kurczaka.' if animal else 'Przyklej gwiazdkę z tyłu prezentu.',13,197,3.25),
        text('Pokoloruj zestawy na różne kolory.',13,208,3.25),
        text('Kółka kierunku pokoloruj na czerwono.',13,215,3.1),
        text('Mały daszek wskazuje przód.',13,222,3.25),
        text('Wytnij po przerywanej linii.',13,229,3.25)))
    for i,x in enumerate((129,177),1):
        stuff.extend((tile(keys[4],'paper',x,211),text(names[keys[4]]+f' gracza {i}',x,236.8,3.5,True,True)))
    stuff.extend((line(13,247,197,247),text('A4  •  DRUKUJ W SKALI 100%  •  PIONKI 40 × 40 MM',13,258,3.3,True),
        text('Wyłącz dopasowanie do strony.',13,267,3.2),line(157,274,197,274),line(157,272.6,157,275.4),line(197,272.6,197,275.4),text('40 mm po wydruku',177,281,3.1,centre=True)))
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
            z.writestr('Czytaj.txt','Osobny pionek w SVG i PNG. Kropki w kolorze czerwonym pokazują ruch, a daszek wskazuje przód. Promocja: odwróć kurczaka na kurę lub prezent na gwiazdkę.')

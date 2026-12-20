from pathlib import Path
from artwork import sets, files, character, svg
import subprocess
from reportlab.lib.utils import ImageReader
src_dir=Path(__file__).resolve().parent
root=src_dir.parent/"build"
for variant,keys in sets.items():
    animal=variant=='Lap-Lwa'
    rr=root/'deliver'/f'Zwierzoszachy-{variant}-instrukcja-A4.pdf'
    src=(src_dir/'layout'/('instr-lion-side.py' if animal else 'instr-santa-illustrated.py')).read_text()
    src=src.replace('from profiles import profile_art','').replace("c=canvas.Canvas(str(base/", "c=canvas.Canvas(str(base/'deliver'/")
    a=src.index("art={'C'")
    b=src.index("names=[",a)
    src=src[:a]+src[b:]
    a=src.index('def icon('); b=src.index('def label(',a)
    src=src[:a]+'''
def icon(i,x,y,s=1,face=1):
    w=24*s
    c.saveState();c.translate(x,y)
    if face == -1: c.rotate(180)
    c.drawImage(images[i],-w/2,-w/2,w,w,mask="auto")
    c.restoreState()
'''+src[b:]
    src=src.replace("art['shrub'](340,715,14,2)","").replace("icon(4,378,719,.65)","")
    a=src.index('for i,x,y,sz'); b=src.index("label(1,",a)
    src=src[:a]+'''for i in range(4):
    icon(i,381+i*46,751,1.63)
'''+src[b:]
    src=src.replace('face=-1 if j==2 else 1','face=-1 if r>=2 else 1').replace('icon(i,x+d/2,y+d/2,1.02','icon(i,x+d/2,y+d/2,1.23')
    intro = 'Usiądźcie naprzeciwko siebie. Górny zestaw na rysunku jest obrócony o 180° i patrzy w dół. Dolny patrzy w górę.'
    start = src.index("body('Usiądźcie ")
    stop = src.index("',35,649",start)
    src=src[:start]+"body('"+intro+src[stop:]
    src=src.replace('Każda strzałka to dozwolony ruch. Góra diagramu oznacza „do przodu”.','Czerwone kropki pokazują, dokąd możesz ruszyć.')
    a=src.index('    cy=373;g=18'); b=src.index('    txt(ds,',a)
    src=src[:a]+'''    icon(i,center,373,2.52)
'''+src[b:]
    src=src.replace('icon(3,52,273,.82);arrow(65,273,79,273,','icon(3,52,273,1.18);arrow(68,273,78,273,').replace('icon(4,93,273,.82)','icon(4,94,273,1.14)')
    src=src.replace('disk(508,93,20,badges[0]);icon(0,508,93,1.29)','icon(0,511,93,1.45)')
    images=[ImageReader(str(root/'assets'/variant/(files[k]+'.png'))) for k in keys]
    exec(src,{'__file__':str(root/'documents.py'),'images':images})
# Use the same character drawings on the board, but not the tile frames or movement dots.
illustrations = root/'board-illustrations'
illustrations.mkdir(exist_ok=True)
keys = sets['Lap-Lwa'][:4]
for k in keys:
    vector = illustrations/f'{k}.svg'
    vector.write_text(svg(character(k),32,32,'-16 -16 32 32'), encoding='utf-8')
    subprocess.run(['inkscape',str(vector),'--export-width=420',
                    '--export-filename='+str(vector.with_suffix('.png'))],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

src=(src_dir/'layout/board-lion.py').read_text()
src=src.replace("'Zwierzoszachy-Lap-Lwa-plansza-A4.pdf'","'deliver/Zwierzoszachy-Lap-Lwa-plansza-A4.pdf'")
a=src.index('# Side illustrations')
b=src.index('for xx,yy,rot,scale',a)
src=src[:a]+'''# Decorations stay outside the 48 mm playing squares.
for i,xx,yy,angle in [(0,20.3,185,-5),(2,189.5,185,5),(3,20.3,93,3),(1,189.5,93,-4)]:
    C.saveState();C.translate(xx,yy);C.rotate(angle)
    C.drawImage(images[i],-12,-12,24,24,mask='auto')
    C.restoreState()
'''+src[b:]
images=[ImageReader(str(illustrations/f'{k}.png')) for k in keys]
exec(src,{'__file__':str(root/'documents.py'),'images':images})

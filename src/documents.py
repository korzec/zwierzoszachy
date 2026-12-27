from io import BytesIO
from pathlib import Path
from PIL import Image
from artwork import sets, files, character, svg
from layout.board_solar import make_board
from board_geometry import ART_SCALE
import subprocess
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
src_dir=Path(__file__).resolve().parent
root=src_dir.parent/"build"
# Use the same character drawings on the board, but not the tile frames or movement dots.
illustrations = root/'board-illustrations'
illustrations.mkdir(exist_ok=True)
keys = sets['Lap-Lwa'][:4]
solar_keys = sets['Uklad-Sloneczny']
for k in keys + solar_keys:
    vector = illustrations/f'{k}.svg'
    vector.write_text(svg(character(k),32,32,'-16 -16 32 32'), encoding='utf-8')
    subprocess.run(['inkscape',str(vector),'--export-width=420',
                    '--export-filename='+str(vector.with_suffix('.png'))],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

src=(src_dir/'layout/board-lion.py').read_text()
src=src.replace("'Zwierzoszachy-Lap-Lwa-plansza-A4.pdf'","'deliver/Zwierzoszachy-Lap-Lwa-plansza-A4.pdf'")
a=src.index('# Side illustrations')
b=src.index('for xx,yy,rot,scale',a)
src=src[:a]+'''# Decorations stay outside the playing squares.
for i,xx,yy,angle in [(0,20.3,185,-5),(2,189.5,185,5),(3,20.3,93,3),(1,189.5,93,-4)]:
    C.saveState();C.translate(xx,yy);C.rotate(angle)
    C.drawImage(images[i],-12,-12,24,24,mask='auto')
    C.restoreState()
'''+src[b:]
images=[ImageReader(str(illustrations/f'{k}.png')) for k in keys]
exec(src,{'__file__':str(root/'documents.py'),'images':images})
make_board(root/'deliver/Zwierzoszachy-Uklad-Sloneczny-plansza-A4.pdf',
           {k: ImageReader(str(illustrations/f'{k}.png')) for k in solar_keys})


# Use the actual printable board surface, without the A4 title/footer.
# Bounds are in millimetres, transformed with the themed artwork.
def board_surface(variant):
    grid_y = 48 if variant == 'Lap-Mikolaja' else 39
    center_y = grid_y + 96
    bounds = (105 + (9-105)*ART_SCALE, center_y-108*ART_SCALE,
              105+(201-105)*ART_SCALE, center_y+106*ART_SCALE)
    path = root/'deliver'/f'Zwierzoszachy-{variant}-plansza-A4.pdf'
    pdf = subprocess.check_output(['pdftoppm', '-r', '144', '-singlefile', '-png', str(path)])
    with Image.open(BytesIO(pdf)) as page:
        x0,y0,x1,y1 = bounds
        w,h = page.size
        art = page.crop((round(x0*w/210), round((297-y1)*h/297),
                         round(x1*w/210), round((297-y0)*h/297))).convert('RGB')
    return ImageReader(art)


def draw_setup_board(c, image, x, y, cell):
    mm_to_pt = cell/48
    c.drawImage(image, x-24*mm_to_pt, y-12*mm_to_pt,
                width=192*mm_to_pt, height=214*mm_to_pt)
    # The original grid gets too faint when reduced for the instruction sheet.
    # Trace the same cell boundaries as vector lines before adding the pieces.
    c.saveState()
    c.setStrokeColor(HexColor('#425e57'))
    c.setLineWidth(1.05)
    grid = c.beginPath()
    grid.rect(x, y, 3*cell, 4*cell)
    for col in (1, 2):
        grid.moveTo(x+col*cell, y)
        grid.lineTo(x+col*cell, y+4*cell)
    for row in (1, 2, 3):
        grid.moveTo(x, y+row*cell)
        grid.lineTo(x+3*cell, y+row*cell)
    c.drawPath(grid, stroke=1, fill=0)
    c.restoreState()


for variant,keys in sets.items():
    animal=variant=='Lap-Lwa'
    src=(src_dir/'layout'/('instr-lion-side.py' if animal else 'instr-santa-illustrated.py')).read_text()
    if variant == 'Uklad-Sloneczny':
        # Reuse the same rule and movement layout; only the theme and wording change.
        for old, new in (
            ('Lap-Mikolaja', 'Uklad-Sloneczny'), ('Łap Mikołaja', 'Układ Słoneczny'),
            ("'Mikołaj','Renifer','Elf','Prezent','Gwiazdka'",
             "'Słońce','Merkury','Wenus','Rakieta','Księżyc'"),
            ('Elf i renifer patrzą w stronę Mikołaja.', 'Wenus i Merkury patrzą w stronę Słońca.'),
            ('Mikołaja, renifera i elfa', 'Słońce, Merkurego i Wenus'),
            ('ustaw prezent.', 'ustaw Rakietę.'),
            ('przyklej gwiazdkę z tyłu prezentu.', 'przyklej Księżyc z tyłu Rakiety.'),
            ('Prezent zmienia się w gwiazdkę', 'Rakieta zmienia się w Księżyc'),
            ('Odwróć go po dojściu', 'Odwróć ją po dojściu'),
            ('Złapaną gwiazdkę wystawiasz jako prezent.', 'Zdobyty Księżyc wystawiasz jako Rakietę.'),
            ('Mikołaja przeciwnika', 'Słońce przeciwnika'), ('swoim Mikołajem', 'swoim Słońcem'),
            ('twojego Mikołaja', 'twojego Słońca'),
            ('#FAF0D8', '#F6E9CE'), ('#F1F6EC', '#EDF2FA'), ('#F9F4E7', '#F6F1FB'),
            ("#284D3F", "#2B3E68"), ("#254E40", "#2B3E68"),
        ):
            src=src.replace(old, new)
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
    src=src.replace('Każda strzałka to dozwolony ruch. Góra diagramu oznacza „do przodu”.','Czerwone kropki pokazują, dokąd możesz ruszyć.')
    a=src.index('    cy=373;g=18'); b=src.index('    txt(ds,',a)
    src=src[:a]+'''    icon(i,center,373,2.52)
'''+src[b:]
    src=src.replace('icon(3,52,273,.82);arrow(65,273,79,273,','icon(3,52,273,1.18);arrow(68,273,78,273,').replace('icon(4,93,273,.82)','icon(4,94,273,1.14)')
    src=src.replace('disk(508,93,20,badges[0]);icon(0,508,93,1.29)','icon(0,511,93,1.45)')
    images=[ImageReader(str(root/'assets'/variant/(files[k]+'.png'))) for k in keys]
    exec(src,{'__file__':str(root/'documents.py'),'images':images,'board_image':board_surface(variant),
              'draw_setup_board':draw_setup_board})

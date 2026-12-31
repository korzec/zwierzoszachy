"""Two A4 sheets for 40 full-size pawns and a folded 9×9 board; tape assembly."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from paper_box9_common import BoxArt, ANIMALS, preview

def generate(path):
    N,L,H=197,203,34.5
    W,D,R=199,205,5.5
    assert 4*40<N and 5*40<L and 193.5<min(N,L) and 30+2<H
    c=canvas.Canvas(str(path),pagesize=A4,invariant=True)
    c.setTitle('Zwierzoszachy 9×9 – pudełko 2 A4')
    with TemporaryDirectory() as tmp:
        a=BoxArt(c,tmp)
        # Page 1: main base with two short walls and two detached lid rims.
        a.cut(3.5,5,203,R);a.cut(3.5,286.5,203,R)
        x=(210-N)/2;y=12.5+H
        a.cut(x,12.5,N,L+2*H);a.fold(x,y,x+N,y);a.fold(x,y+L,x+N,y+L)
        a.wall(ANIMALS[0],x,12.5,N,H,branding="game")
        a.wall(ANIMALS[1],x,y+L,N,H,180,branding="repo")
        a.bottom(x,y,N,L,'Drukuj 100%. Gruba linia: tnij; cienkie kreski w narożnikach: zagnij do tyłu. Dwie duże ścianki z arkusza 2 oraz dwa cienkie paski z arkusza 1 przyklej taśmą do dna i wieczka; połącz narożniki. Wzmocnij od zewnątrz, zamknij gumką. Planszę złóż dwukrotnie; pionki ułóż 5 × 4 w dwóch warstwach.')
        c.showPage()
        # Page 2: main lid with shallow rims and two detached long base walls.
        x=(210-W)/2;y=5+R
        a.cut(x,5,W,D+2*R);a.fold(x,y,x+W,y);a.fold(x,y+D,x+W,y+D)
        a.lid(x,y,W,D)
        for i,yy in enumerate((222,257.5)):
            a.cut(3.5,yy,203,H)
            a.wall(ANIMALS[2+i],3.5,yy,203,H)
        c.showPage()
    c.save()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--preview',type=Path)
    a=p.parse_args();a.output.parent.mkdir(parents=True,exist_ok=True);generate(a.output)
    if a.preview:preview(a.output,a.preview,2)

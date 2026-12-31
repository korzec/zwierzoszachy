"""Three-sheet A4 template for a reinforced cardboard 9×9 storage box."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from paper_box9_common import BoxArt, ANIMALS, preview

def generate(path):
    c=canvas.Canvas(str(path),pagesize=A4,invariant=True)
    c.setTitle('Zwierzoszachy 9×9 – pudełko 3 A4')
    with TemporaryDirectory() as tmp:
        a=BoxArt(c,tmp)
        for w,l,h,is_lid in ((197,205,36,False),(200,208,16,True)):
            x=(210-w)/2;y=(297-l)/2
            a.cut(x,y-h,w,l+2*h);a.fold(x,y,x+w,y);a.fold(x,y+l,x+w,y+l)
            if is_lid:a.lid(x,y,w,l)
            else:
                a.wall(ANIMALS[0],x,y-h,w,h,branding="game")
                a.wall(ANIMALS[1],x,y+l,w,h,180,branding="repo")
                a.bottom(x,y,w,l,'Drukuj 100%. Gruba linia: tnij; cienkie kreski w narożnikach: zagnij do tyłu. Przyklej długie ścianki z arkusza 3 do dna i wieczka, a zakładki do narożników. Wzmocnij tekturą. Planszę złóż dwukrotnie; pionki ułóż 5 × 4 w dwóch warstwach.')
            c.showPage()
        # Long side strips with glue flaps; only short solid corner marks.
        def strip(x,y,length,h,keys=None):
            glue,end=9,10
            points=[(x+glue,y-end),(x+glue+h,y-end),(x+glue+h,y+length+end),
                    (x+glue,y+length+end),(x+glue,y+length),(x,y+length),
                    (x,y),(x+glue,y)]
            a.cut_polygon(points)
            a.fold(x+glue,y,x+glue+h,y);a.fold(x+glue,y+length,x+glue+h,y+length)
            a.fold(x+glue,y,x+glue,y+length)
            if keys:a.wall(keys,x+glue,y,h,length,-90,True)
        a.text(105,13,'ŚCIANKI BOCZNE • A4 • 100%',11,True)
        for i,x in enumerate((7,57)):strip(x,32,205,36,ANIMALS[2+i])
        for x in (111,143):strip(x,32,208,16)
        a.text(105,267,'Grube linie: wytnij. Cienkie kreski w narożnikach: zagnij.',8)
        a.text(105,273,'Dwie szerokie ścianki: dno. Dwie wąskie: wieczko.',8)
        a.control(80,286)
        c.showPage()
    c.save()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--preview',type=Path)
    a=p.parse_args();a.output.parent.mkdir(parents=True,exist_ok=True);generate(a.output)
    if a.preview:preview(a.output,a.preview,3)

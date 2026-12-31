"""Orthographic, depth-buffered README thumbnail from exported STL meshes."""
from pathlib import Path
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
FONT=Path('/usr/share/fonts/truetype/dejavu')
def mesh(name):
    raw=(ROOT/name).read_bytes()
    return np.array([r[3:12] for r in struct.iter_unpack('<12fH',raw[84:])]).reshape(-1,3,3)
def render(tri,col):
    w,h=520,385
    bg=np.array([245,248,245],dtype=np.uint8)
    img=np.broadcast_to(bg,(h,w,3)).copy();zbuf=np.full((h,w),-np.inf)
    view=np.array([.55,-.85,.8]);view/=np.linalg.norm(view)
    right=np.cross([0,0,1],view);right/=np.linalg.norm(right)
    up=np.cross(view,right)
    pts=np.stack([tri@right,tri@up,tri@view],axis=-1)
    norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None]
    light=np.array([-.2,-.6,1.]);light/=np.linalg.norm(light)
    shade=.57+.43*np.maximum(norm@light,0)
    scale=min((w-50)/np.ptp(pts[:,:,0]),(h-45)/np.ptp(pts[:,:,1]))
    pts[:,:,0]=(pts[:,:,0]-(pts[:,:,0].max()+pts[:,:,0].min())/2)*scale+w/2
    pts[:,:,1]=-(pts[:,:,1]-(pts[:,:,1].max()+pts[:,:,1].min())/2)*scale+h/2
    for t,s in zip(pts,shade):
        a,b,c=t
        x0=max(0,int(np.floor(t[:,0].min())));x1=min(w-1,int(np.ceil(t[:,0].max())))
        y0=max(0,int(np.floor(t[:,1].min())));y1=min(h-1,int(np.ceil(t[:,1].max())))
        if x1<x0 or y1<y0:continue
        x,y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-10:continue
        u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d
        v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d
        q=1-u-v;z=u*a[2]+v*b[2]+q*c[2]
        buffer=zbuf[y0:y1+1,x0:x1+1]
        m=(u>=-1e-6)&(v>=-1e-6)&(q>=-1e-6)&(z>buffer)
        buffer[m]=z[m];img[y0:y1+1,x0:x1+1][m]=(np.array(col)*s).astype(np.uint8)
    return Image.fromarray(img)
out=Image.new('RGB',(1100,510),'#f5f8f5')
a=mesh('Pudelko.stl');b=mesh('Wieczko.stl');b[:,:,0]*=-1;b[:,:,2]=9.6-b[:,:,2]
out.paste(render(a,[123,188,166]),(12,53));out.paste(render(b,[181,218,196]),(568,53))
d=ImageDraw.Draw(out);font=lambda n,bold=False:ImageFont.truetype(str(FONT/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),n)
d.text((270,24),'Dno • 40 pionków',anchor='mm',font=font(23,True),fill='#263b35')
d.text((830,24),'Wieczko • 213 × 205 mm',anchor='mm',font=font(23,True),fill='#263b35')
d.text((550,474),'Plansza 193,5 × 193,5 mm po złożeniu • 2 warstwy po 20 pionków',anchor='mm',font=font(20),fill='#263b35')
out.save(ROOT.parents[1]/'docs/previews/9x9-pudelko-3mf.png',optimize=True)

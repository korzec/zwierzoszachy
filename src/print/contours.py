import subprocess
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import binary_closing,binary_opening
from collections import defaultdict
import math
N=640
# Oriented grid boundaries: the filled area is on the right, with holes opposite winding.
def contours(mask):
    edges=defaultdict(set)
    for y,x in zip(*np.where(mask)):
        if not mask[y-1,x]: edges[(x,y)].add((x+1,y))
        if not mask[y,x+1]: edges[(x+1,y)].add((x+1,y+1))
        if not mask[y+1,x]: edges[(x+1,y+1)].add((x,y+1))
        if not mask[y,x-1]: edges[(x,y+1)].add((x,y))
    loops=[]
    while edges:
        first=next(iter(edges));cur=first;prev=None;loop=[]
        while True:
            loop.append(cur)
            choices=edges[cur]
            if len(choices)>1 and prev is not None:
                dx,dy=cur[0]-prev[0],cur[1]-prev[1]
                turn=[(-dy,dx),(dx,dy),(dy,-dx),(-dx,-dy)]
                nxt=min(choices,key=lambda p:turn.index((p[0]-cur[0],p[1]-cur[1])))
            else:nxt=next(iter(choices))
            choices.remove(nxt)
            if not choices:del edges[cur]
            prev,cur=cur,nxt
            if cur==first:break
        loops.append(loop)
    return loops
def area(p):return abs(sum(x*b-y*a for (x,y),(a,b) in zip(p,p[1:]+p[:1])))/2
def rdp(p,tol=1.18):
    a,b=np.array(p[0]),np.array(p[-1]);d=b-a
    if len(p)<3:return p
    if np.linalg.norm(d)>0:
        q=np.array(p)-a
        z=np.abs(q[:,0]*d[1]-q[:,1]*d[0])/np.linalg.norm(d)
    else:z=np.linalg.norm(np.array(p)-a,axis=1)
    i=int(z.argmax())
    if z[i]<=tol:return [p[0],p[-1]]
    return rdp(p[:i+1],tol)[:-1]+rdp(p[i:],tol)
pieces=[]
for f in sorted(Path('engrave').glob('*.svg')):
    subprocess.run(['inkscape',str(f),'--export-width='+str(N),'--export-filename='+str(f.with_suffix('.png'))],check=True,capture_output=True)
    mask=np.array(Image.open(f.with_suffix('.png')).convert('RGBA'))[:,:,3]>120
    mask=binary_opening(binary_closing(mask,iterations=2),iterations=2)
    assert not mask[[0,-1],:].any() and not mask[:,[0,-1]].any()
    v=[]; parts=[]
    for p in contours(mask):
        if area(p)<15:continue
        far=max(range(1,len(p)),key=lambda i:math.dist(p[0],p[i]))
        p=rdp(p[:far+1])[:-1]+rdp(p[far:]+[p[0]])[:-1]
        if len(p)<3:continue
        parts.append(list(range(len(v),len(v)+len(p))))
        v.extend([[round(float(x)*40/N-20,4),round(20-float(y)*40/N,4)] for x,y in p])
    assert len(parts)>=3
    pieces.append(f'if (k=="{f.stem}") polygon(points={v},paths={parts});')
Path('contours.scad').write_text('module common_art(k) {\n'+'\n'.join(pieces)+'\n}\n')

import struct
from math import isclose
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from artwork import ANIMAL_PATHS, moves, sets
for v,keys in sets.items():
    for k,f in zip(keys,['lion','giraffe','elephant','chick']):
        p=Path(v)/'stl'/f'{f}.stl'
        b=p.read_bytes()
        tris=[t[3:12] for t in struct.iter_unpack('<12fH',b[84:])]
        def height(x,y,top):
            results=[]
            for a,b,c,d,e,f,g,h,i in tris:
                det=(e-h)*(a-g)+(g-d)*(b-h)
                if abs(det)<1e-8:continue
                l1=((e-h)*(x-g)+(g-d)*(y-h))/det
                l2=((h-b)*(x-g)+(a-g)*(y-h))/det
                l3=1-l1-l2
                if min(l1,l2,l3)>=-1e-7: results.append(l1*c+l2*f+l3*i)
            return (max if top else min)(results)
        for top,piece in [(True,k)]+([(False,keys[-1])] if f=='chick' else []):
            for x,y in [(a,b) for a in range(-1,2) for b in range(-1,2) if a or b]:
                step=15.15 if piece in ANIMAL_PATHS else 14.45
                actual=height(x*step*(1 if top else -1),-y*step,top)
                exp=(14.16 if top else .56) if (x,y) in moves[piece] else (15 if top else 0)
                assert isclose(actual,exp,abs_tol=.02),(v,piece,top,x,y,actual,exp)
            marker=height(0,18.43,top)
            assert isclose(marker,15 if top else 0,abs_tol=.02),(piece,marker)
        print(v,k,'dot directions verified, no front mark')

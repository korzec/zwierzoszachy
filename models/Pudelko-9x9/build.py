"""Build two editable 3MF files and corresponding manifold STL meshes."""
from pathlib import Path
from collections import Counter
import struct, subprocess, zipfile, xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
CORE="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
TYPES='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
RELS='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
for part,name in [('base','Pudelko'),('lid','Wieczko')]:
    stl=ROOT/(name+'.stl')
    subprocess.run(['openscad','--export-format','binstl','-D',f'part="{part}"','-o',str(stl),str(ROOT/'Pudelko.scad')],check=True)
    raw=stl.read_bytes()
    assert len(raw)==84+50*struct.unpack_from('<I',raw,80)[0]
    vertices=[]; index={}; faces=[]
    for rec in struct.iter_unpack('<12fH',raw[84:]):
        face=[]
        for i in (3,6,9):
            v=tuple(round(n,5) for n in rec[i:i+3])
            if v not in index: index[v]=len(vertices);vertices.append(v)
            face.append(index[v])
        assert len(set(face))==3
        faces.append(face)
    e=Counter((a,b) for t in faces for a,b in zip(t,t[1:]+t[:1]))
    assert all(n==1 and e[b,a]==1 for (a,b),n in e.items()), 'Non-manifold mesh'
    bounds=[(min(v[i] for v in vertices),max(v[i] for v in vertices)) for i in range(3)]
    dims=[b-a for a,b in bounds]
    assert dims[0]<250 and dims[1]<250 and abs(bounds[2][0])<1e-4
    expected=(208.6,200.6,37.6) if part=='base' else (213.1,205.1,9.6)
    assert all(abs(x-y)<.03 for x,y in zip(dims,expected)),dims
    vol=0
    for tri in faces:
        a,b,c=(vertices[i] for i in tri)
        vol+=sum(a[j]*(b[(j+1)%3]*c[(j+2)%3]-b[(j+2)%3]*c[(j+1)%3]) for j in range(3))/6
    assert vol>0
    print(name, 'bounds',dims,'volume cm3',vol/1000)
    m=ET.Element('model',{'unit':'millimeter','xmlns':CORE})
    r=ET.SubElement(m,'resources')
    o=ET.SubElement(r,'object',{'id':'1','name':name,'type':'model'})
    me=ET.SubElement(o,'mesh'); vs=ET.SubElement(me,'vertices'); ts=ET.SubElement(me,'triangles')
    for v in vertices: ET.SubElement(vs,'vertex',dict(zip('xyz',map(str,v))))
    for f in faces: ET.SubElement(ts,'triangle',dict(zip(('v1','v2','v3'),map(str,f))))
    b=ET.SubElement(m,'build')
    ET.SubElement(b,'item',{'objectid':'1','transform':'1 0 0 0 1 0 0 0 1 128 128 0'})
    with zipfile.ZipFile(ROOT/(name+'-A1.3mf'),'w',zipfile.ZIP_DEFLATED) as z:
        for path,data in [('[Content_Types].xml',TYPES),('_rels/.rels',RELS),('3D/3dmodel.model',ET.tostring(m,encoding='utf-8',xml_declaration=True))]:
            z.writestr(path,data)
    with zipfile.ZipFile(ROOT/(name+'-A1.3mf')) as z:
        assert z.testzip() is None and not any('gcode' in n.lower() for n in z.namelist())
# Dimensional fit of board, pieces and lid; manufacturing tolerances require a real test.
assert 5*40 < 205 and 4*40 < 164
assert 2*15 + 1.5 < 36 and 193.5 < 197 and 193.5 < 205

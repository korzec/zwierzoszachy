"""Pack the independently validated tray, line inlay and hinge hardware meshes as an editable 3MF."""
from collections import Counter
import json
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parent
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
CT = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="application/octet-stream"/></Types>'
RELS = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'

def mesh_data(file):
    b = (ROOT / file).read_bytes()
    assert len(b) == 84 + 50 * struct.unpack_from("<I",b,80)[0]
    points, faces, ix = [],[],{}
    for t in struct.iter_unpack("<12fH", b[84:]):
        f = []
        for i in [3,6,9]:
            p = tuple(round(v,6) for v in t[i:i+3])
            if p not in ix:
                ix[p] = len(points)
                points.append(p)
            f.append(ix[p])
        assert len(set(f)) == 3, (file,t)
        faces.append(f)
    edges = Counter((a,b) for a,b,c in faces for a,b in [(a,b),(b,c),(c,a)])
    assert all(v==1 and edges[b,a]==1 for (a,b),v in edges.items()), (file,Counter(edges.values()))
    volume=0
    links={}
    for i,j,k in faces:
        a,b,c = (points[t] for t in (i,j,k))
        volume+=sum(a[l]*(b[(l+1)%3]*c[(l+2)%3]-b[(l+2)%3]*c[(l+1)%3]) for l in range(3))/6
        for p,q in ((i,j),(j,k),(k,i)):
            links.setdefault(p,set()).add(q)
    visited={0}
    stack=[0]
    while stack:
        p=stack.pop()
        for q in links[p]-visited:
            stack.append(q)
            visited.add(q)
    assert len(visited)==len(points) and volume>0
    print(file,len(points),len(faces),round(volume,1))
    return points,faces

def meta(el,key,value): ET.SubElement(el,"metadata",key=key,value=str(value))
def x(el): return ET.tostring(el,encoding="utf-8",xml_declaration=True)

m=ET.Element("model",{"unit":"millimeter","xmlns":CORE,"xml:lang":"pl-PL"})
for k,v in {"Application":"BambuStudio-02.09.02.65","BambuStudio:3mfVersion":"1","Title":"Zwierzoszachy: składana plansza"}.items():
    ET.SubElement(m,"metadata",name=k).text=v
r=ET.SubElement(m,"resources")
b=ET.SubElement(m,"build")
c=ET.Element("config")
p=ET.Element("plate")
for k,v in {"plater_id":1,"plater_name":"Pudełko, 2 kolory","locked":False}.items():
    meta(p,k,str(v).lower())
actual={}
for i,name,fil in [(1,"A.stl",1),(2,"grid.stl",2),(4,"B.stl",1),(8,"pin.stl",1),(9,"retainer.stl",1)]:
    points,faces=mesh_data(name)
    actual[i]=points
    o=ET.SubElement(r,"object",id=str(i),name=name[:-4],type="model")
    me=ET.SubElement(o,"mesh")
    vs=ET.SubElement(me,"vertices")
    for pt in points: ET.SubElement(vs,"vertex",dict(zip("xyz",map(str,pt))))
    ts=ET.SubElement(me,"triangles")
    for f in faces: ET.SubElement(ts,"triangle",dict(zip(("v1","v2","v3"),map(str,f))))
for idx,(i,label,parts,tx,ty) in enumerate([(3,"Połówka A",[1,2],58,19),(5,"Połówka B",[4,2],58,123),
    (10,"Sworzeń 1",[8],216,128),(11,"Sworzeń 2",[8],216,142),
    (12,"Klips 1",[9],225,156),(13,"Klips 2",[9],239,156)],1):
    if i not in parts:
        o=ET.SubElement(r,"object",id=str(i),name=label,type="model")
        co=ET.SubElement(o,"components")
        for j in parts: ET.SubElement(co,"component",objectid=str(j))
    for j in parts:
        assert all(1 < X+tx < 255 and 1 < Y+ty < 255 and Z>=0 for X,Y,Z in actual[j]),name
    ET.SubElement(b,"item",objectid=str(i),printable="1",transform=f"1 0 0 0 1 0 0 0 1 {tx} {ty} 0")
    o=ET.SubElement(c,"object",id=str(i))
    meta(o,"name",label);meta(o,"extruder",1)
    for j in parts:
        q=ET.SubElement(o,"part",id=str(j),subtype="normal_part")
        meta(q,"name","Kratki (kolor 2)" if j==2 else label+" (kolor 1)")
        meta(q,"extruder",2 if j==2 else 1)
        meta(q,"matrix","1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
    ins=ET.SubElement(p,"model_instance")
    for k,v in {"object_id":i,"instance_id":0,"identify_id":idx}.items():meta(ins,k,v)
c.append(p)
cfg=json.loads((ROOT/"profil-A1-PETG-HF.json").read_text())
cfg.update({"layer_height":"0.2","initial_layer_print_height":"0.2","filament_map_mode":"Manual","wall_loops":"3","bottom_shell_layers":"3","top_shell_layers":"3","bottom_shell_thickness":"0.6","top_shell_thickness":"0.6",
            "filament_colour":["#F6EFE0","#2E576B"],"enable_support":"0","wipe_tower_y":["65"],
            "wipe_tower_x":["8"],"print_settings_id":"0.20mm Plansza skladana @BBL A1"})
with zipfile.ZipFile(ROOT/"Zwierzoszachy-Plansza-Pudelko-bez-srub.3mf","w",zipfile.ZIP_DEFLATED) as z:
    for name,value in [("[Content_Types].xml",CT),("_rels/.rels",RELS),("3D/3dmodel.model",x(m)),
        ("Metadata/project_settings.config",json.dumps(cfg,ensure_ascii=False)),("Metadata/model_settings.config",x(c))]:
        z.writestr(name,value)
with zipfile.ZipFile(ROOT/"Zwierzoszachy-Plansza-Pudelko-bez-srub.3mf") as z:
    assert z.testzip() is None and not any("gcode" in name.lower() for name in z.namelist())

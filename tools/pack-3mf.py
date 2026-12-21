"""Pack one editable Bambu Studio plate, from four binary STL designs."""
from collections import Counter
import argparse
import json
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "src/print"
TILES = {
    "Lap-Lwa": ("Lew", "Zyrafa", "Slon", "Kurczak-Kura"),
    "Lap-Mikolaja": ("Mikolaj", "Renifer", "Elf", "Prezent-Gwiazdka"),
    "Uklad-Sloneczny": ("Slonce", "Merkury", "Wenus", "Rakieta-Ksiezyc"),
}
STL_NAMES = ("lion", "giraffe", "elephant", "chick")
TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
  <Default Extension="config" ContentType="application/octet-stream"/>
</Types>"""
RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""


def xml(e):
    return ET.tostring(e, encoding="utf-8", xml_declaration=True)


def meta(parent, k, v):
    ET.SubElement(parent, "metadata", key=k, value=str(v))


def read_stl(path, ink=False):
    data = path.read_bytes()
    assert len(data) == 84 + 50 * struct.unpack_from("<I", data, 80)[0], path
    vertices, faces, index = [], [], {}
    for raw in struct.iter_unpack("<12fH", data[84:]):
        face = []
        for i in (3, 6, 9):
            vertex = tuple(round(v, 6) for v in raw[i:i + 3])
            if vertex not in index:
                index[vertex] = len(vertices)
                vertices.append(vertex)
            face.append(index[vertex])
        assert len(set(face)) == 3, path
        faces.append(face)
    edges = Counter(tuple(sorted((a, b))) for f in faces for a, b in zip(f, f[1:] + f[:1]))
    assert set(edges.values()) == {2}, path
    low = tuple(min(v[i] for v in vertices) for i in range(3))
    high = tuple(max(v[i] for v in vertices) for i in range(3))
    if ink:
        assert all(-18 < low[i] < high[i] < 18 for i in [0,1]),(path,low,high)
        assert abs(high[2]-15)<1e-5 and (abs(low[2]-14.16)<1e-5 or abs(low[2])<1e-5),(path,low,high)
        low=(-20,-20,0)
    else:
        assert tuple(round(b - a, 5) for a, b in zip(low, high)) == (40, 40, 15), path
    return [tuple(x - a for x, a in zip(v, low)) for v in vertices], faces


def make(variant, stl_dir, output, two_colour=False, settings=None):
    model = ET.Element("model", {"unit": "millimeter", "xml:lang": "pl-PL",
                                "xmlns": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"})
    for key, value in {"Application": "BambuStudio-02.09.02.65",
                       "BambuStudio:3mfVersion": "1",
                       "Title": "Zwierzoszachy | " + {"Lap-Lwa": "Łap Lwa", "Lap-Mikolaja": "Łap Mikołaja", "Uklad-Sloneczny": "Układ Słoneczny"}[variant]}.items():
        ET.SubElement(model, "metadata", name=key).text = value
    resources = ET.SubElement(model, "resources")
    build = ET.SubElement(model, "build")
    cfg = ET.Element("config")
    plate = ET.Element("plate")
    meta(plate, "plater_id", 1)
    meta(plate, "plater_name", "8 pionków · 40 × 40 × 15 mm")
    meta(plate, "locked", "false")
    for col, (f, name) in enumerate(zip(STL_NAMES, TILES[variant])):
        path = stl_dir / (f + ".stl")
        if not path.exists():
            path = stl_dir / (name + ".stl")
        vertices, faces = read_stl(path)
        meshes=[(vertices,faces)]
        if two_colour:
            meshes.append(read_stl(path.with_name(path.stem+"-ink.stl"),ink=True))
        for row in range(2):
            stride = 3 if two_colour else 2
            ii = (col * 2 + row) * stride + 1
            oi = ii + stride - 1
            label = f"{name} {row + 1}"
            for j,(verts,triangles) in enumerate(meshes):
                obj = ET.SubElement(resources,"object",id=str(ii+j),type="model",name=label)
                mesh=ET.SubElement(obj,"mesh")
                vs=ET.SubElement(mesh,"vertices")
                for vx in verts:
                    ET.SubElement(vs,"vertex",dict(zip("xyz",(f"{x:.6f}" for x in vx))))
                ts=ET.SubElement(mesh,"triangles")
                for tri in triangles:
                    ET.SubElement(ts,"triangle",dict(zip(("v1","v2","v3"),map(str,tri))))
            outer = ET.SubElement(resources,"object",id=str(oi),type="model",name=label)
            comps=ET.SubElement(outer,"components")
            for j in range(len(meshes)):
                ET.SubElement(comps,"component",objectid=str(ii+j))
            x, y = 36 + col * 48, 84 + row * 48
            assert x + 40 <= 256 and y + 40 <= 256
            ET.SubElement(build, "item", objectid=str(oi), printable="1",
                          transform=f"1 0 0 0 1 0 0 0 1 {x} {y} 0")
            o = ET.SubElement(cfg, "object", id=str(oi))
            meta(o, "name", label)
            meta(o, "extruder", 1)
            for j in range(len(meshes)):
                part = ET.SubElement(o, "part", id=str(ii+j), subtype="normal_part")
                meta(part, "name", label + ((" · wzór i kropki" if j else " · podstawa") if two_colour else ""))
                if two_colour:
                    meta(part, "extruder", j+1)
                meta(part, "matrix", "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
            ins = ET.SubElement(plate, "model_instance")
            for key, val in (("object_id", oi), ("instance_id", 0), ("identify_id", col * 2 + row + 1)):
                meta(ins, key, val)
    cfg.append(plate)
    output.parent.mkdir(parents=True, exist_ok=True)
    profile = json.loads((settings or P / ("a1-petg-hf-2-colours.json" if two_colour else "a1-petg-hf.json")).read_text())
    for key, val in {"layer_height": "0.28", "printer_model": "Bambu Lab A1",
                     "top_shell_layers": "2", "bottom_shell_layers": "2", "enable_support": "0",
                     "filament_settings_id": ["Bambu PETG HF @BBL A1"] * (2 if two_colour else 1)}.items():
        assert profile[key] == val, key
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("3D/3dmodel.model", xml(model))
        z.writestr("Metadata/project_settings.config", json.dumps(profile, ensure_ascii=False))
        z.writestr("Metadata/model_settings.config", xml(cfg))
    with zipfile.ZipFile(output) as z:
        assert len(z.namelist()) == 5 and not any("gcode" in n.lower() for n in z.namelist())
        assert z.testzip() is None
    print(output)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant",choices=TILES)
    p.add_argument("stl",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--two-colour",action="store_true")
    p.add_argument("--settings",type=Path)
    a=p.parse_args()
    make(a.variant,a.stl,a.out,a.two_colour,a.settings)

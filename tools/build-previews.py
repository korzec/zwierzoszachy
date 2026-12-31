"""Generate README thumbnails from the published PDFs and source 3MFs."""
import io
import json
import re
from math import cos, sin, hypot
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/previews"
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
SIZE = (176, 236)
BG = "#e7eeea"


def framed(image):
    image.thumbnail((SIZE[0] - 18, SIZE[1] - 18), Image.Resampling.LANCZOS)
    card = Image.new("RGB", SIZE, BG)
    x, y = ((w - v) // 2 for w, v in zip(card.size, image.size))
    ImageDraw.Draw(card).rectangle(
        (x + 2, y + 3, x + image.width + 2, y + image.height + 3),
        fill="#c6d3cd",
    )
    card.paste(image, (x, y))
    return card


def pdf_preview(path):
    data = subprocess.check_output([
        "pdftoppm", "-scale-to", "320", "-f", "1", "-l", "1",
        "-singlefile", "-png", str(path),
    ])
    with Image.open(io.BytesIO(data)) as image:
        return framed(image.convert("RGB"))


def shogi_board_preview(path):
    # Assemble the four actual printed panels for the README thumbnail.
    import tempfile
    with tempfile.TemporaryDirectory() as out:
        prefix = str(Path(out) / "panel")
        subprocess.run(["pdftoppm", "-r", "100", "-png", str(path), prefix], check=True)
        assembled = Image.new("RGB", (760 * 2, 760 * 2), "white")
        for i in range(4):
            with Image.open(f"{prefix}-{i+1}.png") as im:
                x = im.width * (210-193.5)/420
                y = im.height * (297-193.5)/594
                tile = im.crop((round(x),round(y),round(im.width-x),round(im.height-y))).convert("RGB")
                assembled.paste(tile.resize((760,760)), ((i%2)*760,(i//2)*760))
        return framed(assembled)


def shogi_sections_preview(path):
    # Overview of all five printed sheets, including the last-page assembly diagram.
    import tempfile
    with tempfile.TemporaryDirectory() as out:
        prefix=str(Path(out) / "section")
        subprocess.run(["pdftoppm", "-r", "80", "-png", str(path), prefix], check=True)
        w,h=420,594; gap=8
        overview=Image.new("RGB",(3*w+4*gap,2*h+3*gap),BG)
        for i in range(5):
            with Image.open(f"{prefix}-{i+1}.png") as im:
                overview.paste(im.convert("RGB").resize((w,h),Image.Resampling.LANCZOS),
                               (gap+(i%3)*(w+gap),gap+(i//3)*(h+gap)))
        return overview


def model_preview(path, board=None, expected_items=None):
    with ZipFile(path) as archive:
        model = ET.fromstring(archive.read("3D/3dmodel.model"))
        cfg = ET.fromstring(archive.read("Metadata/model_settings.config"))
        colors = json.loads(archive.read("Metadata/project_settings.config"))["filament_colour"]

    objects = {obj.get("id"): obj for obj in model.findall("m:resources/m:object", NS)}
    objects_config = {obj.get("id"): obj for obj in cfg.findall("./object")}

    # Match the default camera and lighting in docs/podglad-3d/viewer.js.
    # This is just the viewport: no page chrome, plate grid, or labels.
    yaw, elevation = (.48 if board else .20), 1.02
    right = (cos(yaw), sin(yaw), 0)
    up = (-right[1] * sin(elevation), right[0] * sin(elevation), cos(elevation))

    def dot(v, w):
        return sum(a * b for a, b in zip(v, w))

    def cross(a, b):
        return tuple(a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3]
                     for i in range(3))

    toward = cross(right, up)
    light = tuple(t * .72 - r * .35 + u * .57 for t, r, u in zip(toward, right, up))
    light_length = hypot(*light)
    faces = []
    items = model.findall("m:build/m:item", NS)
    assert len(items) == (expected_items if expected_items is not None else (6 if board else 8))
    for index, item in enumerate(items):
        oid = item.get("objectid")
        mat = list(map(float, item.get("transform").split()))
        assert mat[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1]
        parts = {p.get("id"): p for p in objects_config[oid].findall("part")}
        pids = []
        if objects[oid].find("m:mesh", NS) is not None:
            pids.append(oid)
        for component in objects[oid].findall("m:components/m:component", NS):
            assert not component.get("transform")
            pids.append(component.get("objectid"))
        for pid in pids:
            color = colors[int(parts[pid].find("./metadata[@key='extruder']").get("value")) - 1][:7]
            mesh = objects[pid].find("m:mesh", NS)
            v = [tuple(float(p.get(axis)) for axis in "xyz")
                 for p in mesh.findall("m:vertices/m:vertex", NS)]
            if board:
                width, half, hinge = board
                def assemble(x, y, z):
                    poses = (
                        (x, y, z),
                        (width - x, 2 * half - y, z),
                        (22 - 11.72 + x, half + y, hinge - 1.15 + z),
                        (width - 22 + 11.72 - x, half + y, hinge - 1.15 + z),
                        (22 + 10.70 + z, half - y, hinge + x),
                        (width - 22 - 10.70 - z, half + y, hinge + x),
                    )
                    px, py, pz = poses[index]
                    return px, 2 * half - py, -pz
                v = [assemble(*p) for p in v]
            else:
                v = [tuple(x + offset for x, offset in zip(p, mat[9:])) for p in v]
            for t in mesh.findall("m:triangles/m:triangle", NS):
                a, b, c = points = [v[int(t.get("v" + str(i)))] for i in ((1, 3, 2) if board and index == 3 else (1, 2, 3))]
                normal = cross(tuple(y-x for x,y in zip(a,b)), tuple(y-x for x,y in zip(a,c)))
                if dot(normal, toward) <= 1e-8:
                    continue
                brightness = .60 + .40 * max(0, dot(normal, light) / (hypot(*normal) * light_length))
                rgb = tuple(round(int(color[i:i+2],16) * brightness) for i in (1,3,5))
                projected = [(dot(p, right), -dot(p, up)) for p in points]
                depth = sum(dot(p, toward) for p in points) / 3
                faces.append((depth, projected, rgb))

    width, height, margin, supersampling = 220, 136, 13, 3
    xs, ys = zip(*(p for _, poly, _ in faces for p in poly))
    cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    scale = min((width-2*margin)/(max(xs)-min(xs)), (height-2*margin)/(max(ys)-min(ys)))
    scene = Image.new("RGB", (width*supersampling, height*supersampling), "#1d2826")
    draw = ImageDraw.Draw(scene)
    for _, polygon, color in sorted(faces, key=lambda face: face[0]):
        draw.polygon([((width/2+(x-cx)*scale)*supersampling, (height/2+(y-cy)*scale)*supersampling)
                      for x,y in polygon], fill=color)
    return scene.resize((width, height), Image.Resampling.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for variant, prefix in [("Lap-Lwa", "lwa"), ("Lap-Mikolaja", "mikolaja"), ("Uklad-Sloneczny", "uklad-sloneczny")]:
        for stem in ["instrukcja", "plansza", "kolorowanka"]:
            pdf_preview(ROOT / "print" / variant / f"{stem}-A4.pdf").save(
                OUT / f"{prefix}-{stem}.png", optimize=True
            )
        model_preview(ROOT / "models" / variant / "Pionki-A1-2-kolory.3mf").save(
            OUT / f"{prefix}-3mf.png", optimize=True
        )

    large = ROOT / "print" / "Lap-Lwa-9x9"
    if large.exists():
        for stem, name in [("instrukcja-A4.pdf", "instrukcja"), ("plansza-4xA4.pdf", "plansza"), ("kolorowanka-4xA4.pdf", "kolorowanka"), ("pionki-kolor-4xA4.pdf", "kolor")]:
            (shogi_board_preview(large / stem) if name == 'plansza' else pdf_preview(large / stem)).save(OUT / f"9x9-{name}.png", optimize=True)
        shogi_sections_preview(large / "plansza-5xA4.pdf").save(OUT / "9x9-plansza-5xA4.png", optimize=True)
        shogi_sections_preview(large / "plansza-5xA4-5proc.pdf").save(OUT / "9x9-plansza-5xA4-5proc.png", optimize=True)
        model_preview(ROOT / "models/Lap-Lwa-9x9/Pionki-A1-2-kolory.3mf", expected_items=20).save(OUT / "9x9-3mf.png", optimize=True)

    html = (ROOT / "docs/podglad-3d/pudelko.html").read_text(encoding="utf-8")
    pdf_preview(ROOT / "print/Pudelko/pudelko-A4.pdf").save(OUT / "pudelko-papierowe.png", optimize=True)
    pdf_preview(ROOT / "print/Pudelko/plansza-do-pudelka-A4.pdf").save(
        OUT / "plansza-do-pudelka.png", optimize=True
    )
    board = tuple(float(re.search(f'data-{key}="([0-9.]+)"', html)[1])
                  for key in ("board-width", "half-depth", "hinge-height"))
    model_preview(ROOT / "models/Plansza-Skladana/Zwierzoszachy-Plansza-Pudelko-bez-srub.3mf",
                  board).save(OUT / "pudelko-3mf.png", optimize=True)


if __name__ == "__main__":
    main()


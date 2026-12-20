"""Generate README thumbnails from the published PDFs and source 3MFs."""
import io
import json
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


def model_preview(path):
    with ZipFile(path) as archive:
        model = ET.fromstring(archive.read("3D/3dmodel.model"))
        cfg = ET.fromstring(archive.read("Metadata/model_settings.config"))
        colors = json.loads(archive.read("Metadata/project_settings.config"))["filament_colour"]

    objects = {obj.get("id"): obj for obj in model.findall("m:resources/m:object", NS)}
    objects_config = {obj.get("id"): obj for obj in cfg.findall("./object")}

    # Top view: only upward-facing surfaces can be visible. Depth order keeps
    # the colored inlays in front of lower surfaces of the same piece.
    faces = []
    items = model.findall("m:build/m:item", NS)
    assert len(items) == 8
    for item in items:
        oid = item.get("objectid")
        mat = list(map(float, item.get("transform").split()))
        assert mat[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1]
        parts = {p.get("id"): p for p in objects_config[oid].findall("part")}
        for component in objects[oid].findall("m:components/m:component", NS):
            assert not component.get("transform")
            pid = component.get("objectid")
            color = colors[int(parts[pid].find("./metadata[@key='extruder']").get("value")) - 1][:7]
            mesh = objects[pid].find("m:mesh", NS)
            v = [
                tuple(float(p.get(axis)) + offset for axis, offset in zip("xyz", mat[9:]))
                for p in mesh.findall("m:vertices/m:vertex", NS)
            ]
            for t in mesh.findall("m:triangles/m:triangle", NS):
                a, b, c = points = [v[int(t.get("v" + str(i)))] for i in (1, 2, 3)]
                facing = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                if facing > 1e-8:
                    faces.append((sum(p[2] for p in points) / 3, points, color))

    plate = Image.new("RGB", (512, 512), "#343d41")
    draw = ImageDraw.Draw(plate)
    for p in range(0, 512, 32):
        draw.line((p, 0, p, 511), fill="#414c50", width=1)
        draw.line((0, p, 511, p), fill="#414c50", width=1)
    for _, polygon, color in sorted(faces, key=lambda face: face[0]):
        draw.polygon([(2 * x, 512 - 2 * y) for x, y, _ in polygon], fill=color)
    return framed(plate.crop((47, 134, 465, 378)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for variant, prefix in [("Lap-Lwa", "lwa"), ("Lap-Mikolaja", "mikolaja")]:
        for stem in ["instrukcja", "plansza", "kolorowanka"]:
            pdf_preview(ROOT / "print" / variant / f"{stem}-A4.pdf").save(
                OUT / f"{prefix}-{stem}.png", optimize=True
            )
        model_preview(ROOT / "models" / variant / "Pionki-A1-2-kolory.3mf").save(
            OUT / f"{prefix}-3mf.png", optimize=True
        )


if __name__ == "__main__":
    main()

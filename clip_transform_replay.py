"""Actual Inkscape clipping controls; synthetic SVGs only."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from clip_map import clip_mapping

CLIP = "M0 0L.5 0L.5 1L0 1Z"
CASES = {
    "square": ("M20 20L80 20L80 80L20 80Z", "rotate(90 50 50)"),
    "rectangle": ("M20 30L80 30L80 60L20 60Z", "rotate(90 50 50)"),
    "reflection": ("M20 20L80 20L80 80L20 80Z", "matrix(-1 0 0 1 100 0)"),
    "shear": ("M20 20L60 20L60 60L20 60Z", "matrix(1 0 1 1 0 0)"),
}


def fixtures(path, transform):
    mapping = clip_mapping(path, [transform], CLIP)
    matrix = mapping["svg_clip_child_transform"]
    child = mapping["flattened_clip_child"]
    def svg(d, geometry="", clip=CLIP, child_transform="", parent_transform="", solid=False):
        tr = lambda val: f' transform="{val}"' if val else ""
        attr = "" if solid else ' clip-path="url(#c)"'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="150" height="100" '
                f'viewBox="0 0 150 100"><defs><clipPath id="c" '
                f'clipPathUnits="objectBoundingBox"{tr(parent_transform)}>'
                f'<path d="{clip}"{tr(child_transform)}/></clipPath></defs>'
                f'<path d="{d}" fill="#369"{attr}{tr(geometry)}/></svg>')
    flat = mapping["path"]
    return {"original": svg(path, transform), "flat": svg(flat),
            "parent_transform": svg(flat, parent_transform=matrix),
            "child_transform": svg(flat, child_transform=matrix),
            "baked_child": svg(flat, clip=child),
            "solid_original": svg(path, transform, solid=True),
            "solid_flat": svg(flat, solid=True)}


def render():
    from PIL import Image
    app = shutil.which("inkscape")
    if not app:
        raise RuntimeError("Inkscape required")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        env = dict(os.environ, INKSCAPE_PROFILE_DIR=str(root/"profile"),
                   XDG_CACHE_HOME=str(root/"cache"))
        outputs = {}
        for label, (path, transform) in CASES.items():
            images = {}
            for key, source in fixtures(path, transform).items():
                svg, png = root/(key+".svg"), root/(key+".png")
                svg.write_text(source, encoding="utf-8")
                subprocess.run([app, str(svg), "--export-type=png", f"--export-filename={png}"],
                               env=env, check=True, capture_output=True, timeout=30)
                with Image.open(png) as im:
                    if im.size != (150, 100):
                        raise ValueError("unexpected image size")
                    images[key] = im.convert("RGBA").tobytes()
            result = {}
            for key, value in images.items():
                reference = images["solid_original" if key.startswith("solid") else "original"]
                result[key] = {"alpha_changed": sum(a != b for a, b in
                                                    zip(reference[3::4], value[3::4])),
                               "rgba_changed": sum(reference[i:i+4] != value[i:i+4]
                                                   for i in range(0, len(value), 4))}
            outputs[label] = result
        return outputs


if __name__ == "__main__":
    print(json.dumps(render(), indent=2))

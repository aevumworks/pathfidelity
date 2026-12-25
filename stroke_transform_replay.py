"""Real Inkscape control: exact centerline flattening is not stroke flattening.

Only synthetic axis-aligned rectangles. Requires Inkscape and Pillow.
No general stroke-outline conversion is claimed.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from affine_path import flatten

PATH = "M20 20L60 20L60 60L20 60Z"
# The miter-joined axis-aligned rectangle's exact width-four stroke outline.
OUTLINE = "M18 18L62 18L62 62L18 62ZM22 22L58 22L58 58L22 58Z"
WIDTH, HEIGHT = 180, 150


def markup(d, *, transform=None, stroke_width=4, outline=False):
    tr = f' transform="{transform}"' if transform else ""
    presentation = 'fill="black" fill-rule="evenodd"' if outline else (
        f'fill="none" stroke="black" stroke-width="{stroke_width}" stroke-linejoin="miter"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
            f'viewBox="0 0 {WIDTH} {HEIGHT}"><path d="{d}" {presentation}{tr}/></svg>')


def fixture():
    nonuniform = flatten(PATH, ["scale(2 1)"])["path"]
    uniform = flatten(PATH, ["scale(2)"])["path"]
    outlined = flatten(OUTLINE, ["scale(2 1)"])["path"]
    return {
        "nonuniform": markup(PATH, transform="scale(2 1)"),
        "flat_4": markup(nonuniform, stroke_width=4),
        "flat_6": markup(nonuniform, stroke_width=6),
        "flat_8": markup(nonuniform, stroke_width=8),
        "outline": markup(outlined, outline=True),
        "uniform": markup(PATH, transform="scale(2)"),
        "uniform_flat_8": markup(uniform, stroke_width=8),
    }


def measure(mask, top):
    # Middle of the left and top edges, away from all corner joins.
    return {"vertical_edge_width_px":sum(mask.getpixel((x,top+20))>=128 for x in range(28,53)),
            "horizontal_edge_width_px":sum(mask.getpixel((80,y))>=128 for y in range(top-12,top+13))}


def render_all():
    from PIL import Image
    exe = shutil.which("inkscape")
    if not exe:
        raise RuntimeError("Inkscape not installed")
    with tempfile.TemporaryDirectory() as name:
        p=Path(name)
        env={**os.environ,"INKSCAPE_PROFILE_DIR":str(p/"profile"),"XDG_CACHE_HOME":str(p/"cache")}
        masks={}
        for key,svg in fixture().items():
            source=p/(key+".svg")
            raster=p/(key+".png")
            source.write_text(svg,encoding="utf-8")
            subprocess.run([exe,str(source),"--export-type=png",f"--export-filename={raster}",
                            f"--export-width={WIDTH}",f"--export-height={HEIGHT}"],
                           env=env,check=True,capture_output=True)
            with Image.open(raster) as img:
                masks[key]=img.convert("RGBA").getchannel("A")
        result={}
        for key,mask in masks.items():
            base=masks["uniform" if key.startswith("uniform") else "nonuniform"]
            result[key]={**measure(mask,40 if key.startswith("uniform") else 20),
                         "alpha_pixels_different":sum(a!=b for a,b in zip(mask.tobytes(),base.tobytes()))}
        return result


if __name__ == "__main__":
    print(json.dumps(render_all(),sort_keys=True,indent=2))

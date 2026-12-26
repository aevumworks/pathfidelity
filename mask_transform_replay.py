"""Native raster replay for explicit region and content mapping of SVG masks."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from mask_map import remap

PATH = "M20 20L80 20L80 80L20 80Z"
REGION = ("12","12","84","84")
SIZE = 120
CASES = {"translation":"translate(8 4)", "quarter_turn":"rotate(90 50 50)",
         "scale":"scale(1.25)", "reflection":"translate(100 0) scale(-1 1)"}


def markup(path, transform="", region=REGION, content="", solid=False):
    x,y,w,h = region
    mask = "" if solid else ' mask="url(#m)"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" '
            f'viewBox="0 0 {SIZE} {SIZE}"><defs><mask id="m" maskUnits="userSpaceOnUse" '
            f'maskContentUnits="userSpaceOnUse" x="{x}" y="{y}" width="{w}" height="{h}">'
            f'<g transform="{content}"><rect x="12" y="12" width="84" height="84" fill="#fff"/>'
            '<rect x="25" y="30" width="15" height="50" fill="#000"/>'
            '<rect x="60" y="22" width="18" height="18" fill="#888"/></g></mask></defs>'
            f'<path d="{path}" fill="#369"{mask} transform="{transform}"/></svg>')


def replay():
    from PIL import Image
    exe = shutil.which("inkscape")
    if not exe:
        raise RuntimeError("Inkscape unavailable")
    rows = []
    with TemporaryDirectory() as td:
        root = Path(td)
        env = {**os.environ, "INKSCAPE_PROFILE_DIR": str(root/"profile"),
               "XDG_CACHE_HOME": str(root/"cache")}
        def render(name, svg):
            src, output = root/(name+".svg"),root/(name+".png")
            src.write_text(svg, encoding="utf-8")
            subprocess.run([exe,str(src),"--export-type=png",f"--export-filename={output}"],
                           capture_output=True,check=True,env=env,timeout=30)
            with Image.open(output) as image:
                if image.size != (SIZE,SIZE):
                    raise RuntimeError("unexpected raster dimensions")
                return image.convert("RGBA").tobytes()
        def difference(a,b):
            return {"rgba_changed":sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4)),
                    "alpha_changed":sum(a[i]!=b[i] for i in range(3,len(a),4))}
        for name, transform in CASES.items():
            result=remap(PATH,[transform],REGION)
            flat=result["path"]
            region=tuple(result["mask_region"][k] for k in ("x","y","width","height"))
            ref=render(name+"-ref",markup(PATH,transform))
            naive=render(name+"-naive",markup(flat))
            mapped=render(name+"-mapped",markup(flat,region=region,content=result["mask_content_group_transform"]))
            solid=render(name+"-solid",markup(PATH,transform,solid=True))
            solid_flat=render(name+"-solid-flat",markup(flat,solid=True))
            rows.append({"case":name,"naive":difference(ref,naive),"mapped":difference(ref,mapped),
                         "solid":difference(solid,solid_flat)})
    return rows


if __name__=="__main__":
    print(json.dumps(replay(),indent=2))

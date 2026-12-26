"""Native SVG non-scaling stroke control at two CSS viewport sizes."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from affine_path import flatten
from stroke_transform_replay import PATH,WIDTH,HEIGHT,markup


def fixture(scale):
    if scale not in (1,2):raise ValueError("fixed synthetic viewport scales only")
    flat=flatten(PATH,["scale(2 1)"])["path"]
    def nss(svg):
        return svg.replace('stroke-width="4"','stroke-width="4" vector-effect="non-scaling-stroke"')
    variants={"source":nss(markup(PATH,transform="scale(2 1)")),
              "preserved":nss(markup(flat)),
              "dropped":markup(flat),
              "ordinary_source":markup(PATH,transform="scale(2 1)")}
    return {name:svg.replace(f'width="{WIDTH}" height="{HEIGHT}"',
                             f'width="{WIDTH*scale}" height="{HEIGHT*scale}"')
            for name,svg in variants.items()}


def replay():
    from PIL import Image
    exe=shutil.which("inkscape")
    if not exe:raise RuntimeError("Inkscape unavailable")
    results=[]
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        env={**os.environ,"INKSCAPE_PROFILE_DIR":str(root/"profile"),"XDG_CACHE_HOME":str(root/"cache")}
        for scale in (1,2):
            pics={}
            for name,text in fixture(scale).items():
                svg=root/(name+".svg");png=root/(name+".png")
                svg.write_text(text,encoding="utf-8")
                subprocess.run([exe,str(svg),"--export-type=png",f"--export-filename={png}"],
                               env=env,check=True,capture_output=True,timeout=30)
                with Image.open(png) as im:
                    pics[name]=im.convert("RGBA")
            reference=pics["source"].tobytes()
            for name,pic in pics.items():
                if pic.size!=(WIDTH*scale,HEIGHT*scale):raise ValueError("unexpected viewport export")
                pixels=pic.tobytes()
                sides=sum(pic.getpixel((x,40*scale))[3]>=128 for x in range(25*scale,55*scale))
                top=sum(pic.getpixel((80*scale,y))[3]>=128 for y in range(10*scale,35*scale))
                results.append({"viewport_scale":scale,"variant":name,
                    "vertical_width_px":sides,"horizontal_width_px":top,
                    "different_rgba_pixels":sum(pixels[i:i+4]!=reference[i:i+4] for i in range(0,len(pixels),4))})
        version=subprocess.check_output([exe,"--version"],text=True,env=env).strip()
    return {"renderer":version,"rows":results}


if __name__=="__main__":print(json.dumps(replay(),indent=2))

"""Native raster calibration of a sole user-space feOffset filter."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from offset_filter_map import geometric_candidate

PATH="M20 20L70 20L70 60L20 60Z"
REGION=("15","15","65","60")
OFFSET=("12","5")
SIZE=150
CASES={"translation":"translate(15 6)","quarter_turn":"rotate(90 50 50)",
       "axis_scale":"scale(1.5 1.25)","reflection":"translate(120 0) scale(-1 1)"}


def markup(path,transform="",region=REGION,offset=OFFSET,solid=False):
    x,y,w,h=region
    dx,dy=offset
    effect="" if solid else ' filter="url(#f)"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}">'
            f'<defs><filter id="f" filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse" '
            f'x="{x}" y="{y}" width="{w}" height="{h}"><feOffset in="SourceGraphic" '
            f'dx="{dx}" dy="{dy}"/></filter></defs>'
            f'<path d="{path}" transform="{transform}" fill="#369"{effect}/></svg>')


def replay():
    from PIL import Image
    exe=shutil.which("inkscape")
    if not exe:
        raise RuntimeError("Inkscape unavailable")
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        env={**os.environ,"INKSCAPE_PROFILE_DIR":str(root/"profile"),"XDG_CACHE_HOME":str(root/"cache")}
        def render(name,svg):
            src,png=root/(name+".svg"),root/(name+".png")
            src.write_text(svg)
            subprocess.run([exe,str(src),"--export-type=png",f"--export-filename={png}"],
                           check=True,capture_output=True,env=env,timeout=30)
            with Image.open(png) as im:
                if im.size!=(SIZE,SIZE):
                    raise RuntimeError("unexpected image size")
                return im.convert("RGBA").tobytes()
        def diff(a,b):
            return {"rgba_changed":sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4)),
                    "alpha_changed":sum(a[i]!=b[i] for i in range(3,len(a),4))}
        rows=[]
        for name,t in CASES.items():
            r=geometric_candidate(PATH,[t],REGION,OFFSET)
            region=tuple(r["filter_region"][k] for k in ("x","y","width","height"))
            offset=tuple(r["offset"][k] for k in ("dx","dy"))
            flat=r["path"]
            ref=render(name+"-ref",markup(PATH,t))
            naive=render(name+"-naive",markup(flat))
            only_offset=render(name+"-offset",markup(flat,offset=offset))
            mapped=render(name+"-mapped",markup(flat,region=region,offset=offset))
            solid=render(name+"-solid",markup(PATH,t,solid=True))
            solid_flat=render(name+"-solidflat",markup(flat,solid=True))
            rows.append({"case":name,"naive":diff(ref,naive),"offset_only":diff(ref,only_offset),
                         "mapped":diff(ref,mapped),"solid":diff(solid,solid_flat)})
        return rows


if __name__=="__main__":
    print(json.dumps(replay(),indent=2))

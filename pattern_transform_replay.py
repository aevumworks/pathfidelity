"""Native raster controls for user-space SVG pattern mapping after path flattening."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from pattern_map import remap

PATH="M20 20L80 20L80 80L20 80Z"
SIZE=120
CASES={"rotation":("rotate(90 50 50)",""),
       "translation":("translate(7 3)",""),
       "rotation_existing":("rotate(90 50 50)","translate(2 3)"),
       "scale":("scale(1.25)","")}


def markup(path,transform="",pattern_transform="",solid=False):
    transform=f' transform="{transform}"' if transform else ""
    paint=f' patternTransform="{pattern_transform}"' if pattern_transform else ""
    fill="#369" if solid else "url(#p)"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" '
            f'viewBox="0 0 {SIZE} {SIZE}"><defs><pattern id="p" patternUnits="userSpaceOnUse" '
            f'patternContentUnits="userSpaceOnUse" width="10" height="12"{paint}>'
            '<rect width="10" height="12" fill="#fd0"/><rect width="4" height="12" fill="#246"/>'
            '<rect x="4" y="0" width="6" height="4" fill="#e45"/></pattern></defs>'
            f'<path d="{path}" fill="{fill}"{transform}/></svg>')


def replay():
    from PIL import Image
    exe=shutil.which("inkscape")
    if not exe:
        raise RuntimeError("Inkscape unavailable")
    results=[]
    with TemporaryDirectory() as td:
        root=Path(td)
        env={**os.environ,"INKSCAPE_PROFILE_DIR":str(root/"profile"),
             "XDG_CACHE_HOME":str(root/"cache")}
        def render(name,svg):
            src,output=root/(name+".svg"),root/(name+".png")
            src.write_text(svg,encoding="utf-8")
            subprocess.run([exe,str(src),"--export-type=png",f"--export-filename={output}"],
                           capture_output=True,check=True,env=env,timeout=30)
            with Image.open(output) as im:
                assert im.size==(SIZE,SIZE)
                return im.convert("RGBA").tobytes()
        for name,(transform,old) in CASES.items():
            mapping=remap(PATH,[transform],old or None)
            flat=mapping["path"]
            assert mapping["svg_pattern_transform"] is not None
            reference=render(name+"-ref",markup(PATH,transform,old))
            naive=render(name+"-naive",markup(flat,pattern_transform=old))
            mapped=render(name+"-mapped",markup(flat,pattern_transform=mapping["svg_pattern_transform"]))
            solid_ref=render(name+"-solid",markup(PATH,transform,old,True))
            solid_flat=render(name+"-flat-solid",markup(flat,solid=True))
            def diff(a,b):
                return {"rgba_changed":sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4)),
                        "alpha_changed":sum(a[i]!=b[i] for i in range(3,len(a),4))}
            results.append({"case":name,"naive":diff(reference,naive),"mapped":diff(reference,mapped),
                            "solid":diff(solid_ref,solid_flat)})
    return results


if __name__=="__main__":
    print(json.dumps(replay(),indent=2))

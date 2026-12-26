"""Compare authored CSS rotation and explicit SVG equivalent in Inkscape."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from rotation_origin_witness import resolve


def fixture():
    def markup(attr):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">'
                '<path d="M20 20 H60 V40 H20 Z" fill="red" '+attr+'/></svg>')
    result={"unrotated":markup(""),"origin_zero":markup('transform="rotate(90)"')}
    for name,box in (("fill_box",(20,20,40,20)),("view_box",(0,0,100,100))):
        result[name+"_css"]=markup('style="transform:rotate(90deg);transform-origin:50% 50%;'
                                    'transform-box:'+name.replace("_","-")+'"')
        result[name+"_attribute"]=markup('transform="'+resolve(box,(50,50),90)["transform"]+'"')
    return result


def replay():
    from PIL import Image
    exe=shutil.which("inkscape")
    if not exe:raise RuntimeError("Inkscape unavailable")
    with TemporaryDirectory() as td:
        root=Path(td)
        env={**os.environ,"INKSCAPE_PROFILE_DIR":str(root/"profile"),"XDG_CACHE_HOME":str(root/"cache")}
        images={}
        for label,source in fixture().items():
            svg=root/(label+".svg");png=root/(label+".png")
            svg.write_text(source,encoding="utf-8")
            subprocess.run([exe,str(svg),"--export-type=png",f"--export-filename={png}"],
                           env=env,check=True,capture_output=True,timeout=30)
            with Image.open(png) as im:
                images[label]=im.convert("RGBA")
        rows=[]
        for name,im in images.items():
            if im.size!=(100,100):raise ValueError("unexpected raster size")
            pixels=im.tobytes()
            expected=images[name.replace("_css","_attribute")].tobytes()
            rows.append({"variant":name,"alpha_bounds":list(im.getbbox()) if im.getbbox() else None,
                         "different_from_attribute_pixels":sum(pixels[i:i+4]!=expected[i:i+4] for i in range(0,len(pixels),4))})
        version=subprocess.check_output([exe,"--version"],text=True,env=env).strip()
    return {"renderer":version,"rows":rows}


if __name__=="__main__":print(json.dumps(replay(),indent=2))

"""Actual Inkscape rendering of synthetic visible-overflow symbol instances."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from symbol_map import symbol_mapping


def replay():
    from PIL import Image
    exe=shutil.which("inkscape")
    if not exe: raise RuntimeError("Inkscape unavailable")
    x,y,w,h="15","18","80","60"
    vb="10 20 20 10"
    path="M10 20H26V24H16V29H10Z"
    result={}
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        env={**os.environ,"INKSCAPE_PROFILE_DIR":str(root/"profile"),"XDG_CACHE_HOME":str(root/"cache")}
        def render(name,body):
            f=root/(name+".svg");out=root/(name+".png")
            f.write_text('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="120" height="100" viewBox="0 0 120 100">'+body+'</svg>',encoding="utf-8")
            subprocess.run([exe,str(f),"--export-type=png",f"--export-filename={out}"],env=env,check=True,capture_output=True)
            with Image.open(out) as image:
                return image.convert("RGBA").tobytes()
        def difference(a,b):
            return sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4))
        for i,aspect in enumerate(("xMidYMid meet","none","xMaxYMin slice")):
            matrix=symbol_mapping(vb,aspect,x,y,w,h)
            if any(v.denominator!=1 for v in matrix):
                raise RuntimeError("fixture should have exact integer matrix")
            reference=f'<defs><symbol id="s" viewBox="{vb}" preserveAspectRatio="{aspect}" overflow="visible"><path d="{path}" fill="#123456"/></symbol></defs><use xlink:href="#s" x="{x}" y="{y}" width="{w}" height="{h}"/>'
            exact=f'<path d="{path}" fill="#123456" transform="matrix({" ".join(map(str,matrix))})"/>'
            naive=f'<path d="{path}" fill="#123456" transform="translate({x} {y})"/>'
            original=render(f"{i}-symbol",reference)
            explicit=render(f"{i}-mapped",exact)
            translated=render(f"{i}-translated",naive)
            result[aspect]={"matrix":list(map(str,matrix)),"mapped_rgba_mismatches":difference(original,explicit),
                            "translation_only_rgba_mismatches":difference(original,translated)}
        # Clipping is independent of viewport coordinate mapping. An explicit
        # crop changes the native slice rendering even though the matrix is unchanged.
        crop=f'<defs><clipPath id="crop" clipPathUnits="userSpaceOnUse"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#crop)">{exact}</g>'
        result["slice_explicit_clip_mismatches"]=difference(original,render("slice-clipped",crop))
    return result


if __name__=="__main__":
    print(json.dumps(replay(),indent=2))

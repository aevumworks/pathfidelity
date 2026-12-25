"""Actual Inkscape alpha comparison for authored rectangles before/after opacity flattening."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from opacity_pixel_support import inspect
from fractions import Fraction

CASES={
    "overlap":[["10","10","50","50"],["30","30","70","70"]],
    "disjoint":[["10","10","50","50"],["60","55","100","95"]],
    "integer_touch":[["10","10","50","50"],["50","10","90","50"]],
    "fractional_touch":[["10.5","10","50.5","50"],["50.5","10","90.5","50"]],
    "fractional_gap":[["10.5","10","50.5","50"],["50.6","10","90.6","50"]],
}


def render_all():
    from PIL import Image
    exe=shutil.which("inkscape")
    if not exe:raise RuntimeError("Inkscape unavailable")
    result={}
    with TemporaryDirectory() as td:
        root=Path(td);(root/"profile").mkdir()
        env=dict(os.environ,INKSCAPE_PROFILE_DIR=str(root/"profile"),XDG_CACHE_HOME=str(root/"cache"))
        for name,rectangles in CASES.items():
            frames=[]
            for flatten in (False,True):
                elements=[]
                for x,y,x1,y1 in rectangles:
                    width=float(Fraction(x1)-Fraction(x));height=float(Fraction(y1)-Fraction(y))
                    alpha=' opacity=".5"' if flatten else ''
                    elements.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="#c02020"{alpha}/>')
                body=''.join(elements);body=body if flatten else f'<g opacity=".5">{body}</g>'
                svg=root/"sample.svg";png=root/"sample.png"
                svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="110" height="110">{body}</svg>')
                subprocess.run([exe,str(svg),"--export-type=png",f"--export-filename={png}"],check=True,capture_output=True,env=env,timeout=30)
                with Image.open(png) as im:
                    assert im.size==(110,110)
                    frames.append(im.convert("RGBA").tobytes())
            a,b=frames
            result[name]={**inspect(rectangles),
                "rgba_changed":sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4)),
                "alpha_changed":sum(a[i]!=b[i] for i in range(3,len(a),4)),
                "nonzero_alpha_mask_changed":sum((a[i]>0)!=(b[i]>0) for i in range(3,len(a),4))}
    return result


if __name__=="__main__":print(json.dumps(render_all(),indent=2))

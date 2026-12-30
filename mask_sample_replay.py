"""Measure native SVG mask patch outputs independently of the reference."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from PIL import Image
from mask_sample_receipt import review

def run():
    patches = [(g,a) for a in ("1","1/2") for g in (0,128,255)]
    modes = [("default","","luminance"),
             ("attribute-luminance",'mask-type="luminance"',"luminance"),
             ("attribute-alpha",'mask-type="alpha"',"alpha"),
             ("style-luminance",'style="mask-type:luminance"',"luminance"),
             ("style-alpha",'style="mask-type:alpha"',"alpha")]
    defs=[]; targets=[]
    for i,(name,decl,mode) in enumerate(modes):
        children="".join(f'<rect x="{x*20}" y="{i*20}" width="20" height="20" fill="#{g:02x}{g:02x}{g:02x}" opacity="{1 if a=="1" else 0.5}"/>' for x,(g,a) in enumerate(patches))
        defs.append(f'<mask id="m{i}" maskUnits="userSpaceOnUse" maskContentUnits="userSpaceOnUse" color-interpolation="sRGB" x="0" y="{i*20}" width="120" height="20" {decl}>{children}</mask>')
        targets.append(f'<rect y="{i*20}" width="120" height="20" fill="#2468ac" mask="url(#m{i})"/>')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="100"><defs>{"".join(defs)}</defs>{"".join(targets)}</svg>'
    with TemporaryDirectory(prefix="mask-sample-") as td:
        d=Path(td);source=d/"input.svg";output=d/"output.png";source.write_text(svg)
        subprocess.run(["inkscape",str(source),"--export-filename="+str(output)],check=True,capture_output=True,timeout=45)
        with Image.open(output) as source_img:
            im=source_img.convert("RGBA")
            if im.size != (120,100): raise ValueError("native raster dimensions")
            rows=[{"declaration":name,"mode":mode,"gray":g,"opacity":a,**review(g,a,mode,im.getpixel((x*20+10,i*20+10))[3])}
                  for i,(name,decl,mode) in enumerate(modes) for x,(g,a) in enumerate(patches)]
    return {"cases":rows,"matched":sum(r["matched"] for r in rows)}

if __name__=="__main__":print(json.dumps(run(),indent=2,sort_keys=True))

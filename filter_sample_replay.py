"""Native Inkscape component-transfer interior sample; no external SVG assets."""
import json,subprocess,tempfile
from pathlib import Path
from PIL import Image
from filter_sample_receipt import review

def run():
    colors=("#ffffff","#808080","#204080","#e01060")
    cases=[(color,slope,f,p) for color in colors for slope in ("1/2","3/4")
           for f,p in (("sRGB",None),("linearRGB",None),(None,None),("sRGB","linearRGB"),("linearRGB","sRGB"))]
    defs=[];rects=[]
    for i,(color,slope,f,p) in enumerate(cases):
        fattr="" if f is None else f' color-interpolation-filters="{f}"'
        pattr="" if p is None else f' color-interpolation-filters="{p}"'
        s="0.5" if slope=="1/2" else "0.75"
        funcs="".join(f'<feFunc{k} type="linear" slope="{s}"/>' for k in "RGB")
        defs.append(f'<filter id="f{i}"{fattr}><feComponentTransfer{pattr}>{funcs}</feComponentTransfer></filter>')
        rects.append(f'<rect x="4" y="{i*20+4}" width="12" height="12" fill="{color}" filter="url(#f{i})"/>')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="{20*len(cases)}"><defs>{"".join(defs)}</defs>{"".join(rects)}</svg>'
    rows=[]
    with tempfile.TemporaryDirectory(prefix="filter-sample-") as td:
        d=Path(td);src=d/"input.svg";out=d/"output.png";src.write_text(svg)
        subprocess.run(["inkscape",str(src),"--export-filename="+str(out)],check=True,capture_output=True,timeout=40)
        with Image.open(out) as im:
            rgba=im.convert("RGBA")
            if rgba.size!=(20,20*len(cases)):raise ValueError("native raster size")
            for i,(color,slope,f,p) in enumerate(cases):
                resolved=p or f or "linearRGB"
                result=review(color,slope,resolved,list(rgba.getpixel((10,20*i+10))))
                rows.append({"color":color,"slope":slope,"filter_mode":f,"primitive_mode":p,
                             "resolved_mode":resolved,**result})
    pairs=[]
    for i in range(0,len(rows),5):
        a,b,c,d,e=rows[i:i+5]
        pairs.append({"color":a["color"],"slope":a["slope"],
                      "default_equals_linear":c["observed_rgba"]==b["observed_rgba"],
                      "srgb_override_equals_srgb":e["observed_rgba"]==a["observed_rgba"],
                      "linear_override_equals_linear":d["observed_rgba"]==b["observed_rgba"],
                      "mode_pixels_differ":a["observed_rgba"]!=b["observed_rgba"]})
    return {"inkscape":subprocess.check_output(["inkscape","--version"],text=True,stderr=subprocess.DEVNULL).strip(),
            "cases":rows,"matched":sum(x["matched"] for x in rows),"pairs":pairs}
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))

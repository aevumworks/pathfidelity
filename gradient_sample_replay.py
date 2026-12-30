"""Render fictional gradients with actual Inkscape, compare exact midpoint contract."""
import json,subprocess,tempfile
from pathlib import Path
from PIL import Image
from gradient_sample_receipt import compare

def run():
    cases=[(a,b,m) for a,b in (('#000000','#ffffff'),('#ff0000','#0000ff'),('#0044ff','#ffdd00')) for m in ('sRGB','linearRGB')]
    defs=[];rects=[]
    for i,(a,b,m) in enumerate(cases):
        defs.append(f'<linearGradient id="g{i}" color-interpolation="{m}"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
        rects.append(f'<rect y="{i*16}" width="101" height="16" fill="url(#g{i})"/>')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="101" height="{16*len(cases)}"><defs>{"".join(defs)}</defs>{"".join(rects)}</svg>'
    with tempfile.TemporaryDirectory(prefix='gradient-sample-') as td:
        d=Path(td);src=d/'input.svg';out=d/'output.png';src.write_text(svg)
        subprocess.run(['inkscape',str(src),'--export-filename='+str(out)],capture_output=True,check=True,timeout=40)
        with Image.open(out) as im:
            im=im.convert('RGBA');rows=[]
            if im.size!=(101,16*len(cases)):raise ValueError('unexpected native raster size')
            for i,(a,b,m) in enumerate(cases):
                plan={'start':a,'end':b,'t':'1/2','color_interpolation':m,'tolerance':2}
                r=compare(plan,list(im.getpixel((50,8+16*i))));rows.append({'start':a,'end':b,'mode':m,**r})
    return {'cases':rows,'matched':sum(x['matched'] for x in rows)}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))

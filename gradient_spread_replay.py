"""Actual Inkscape raster samples outside an explicit user-space gradient segment."""
import json,tempfile,subprocess
from pathlib import Path
from fractions import Fraction
from PIL import Image
from gradient_spread_receipt import compare


def replay():
    rows=[];modes=('default','pad','repeat','reflect');colors=(('#000000','#ffffff'),('#0020ff','#ff2000'))
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);f=d/'source.svg';p=d/'out.png'
        for start,end in colors:
            for mode in modes:
                attr='' if mode=='default' else f' spreadMethod="{mode}"'
                f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="121" height="20"><defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="40.5" y1="0" x2="80.5" y2="0" color-interpolation="sRGB"{attr}><stop stop-color="{start}"/><stop offset="1" stop-color="{end}"/></linearGradient></defs><rect width="121" height="20" fill="url(#g)"/></svg>')
                before=f.read_bytes();subprocess.run(['inkscape',str(f),'--export-filename='+str(p)],check=True,capture_output=True,timeout=30)
                with Image.open(p) as im:
                    im=im.convert('RGBA');assert im.size==(121,20);samples=[]
                    for x in (10,30,50,70,90,110):
                        t=str(Fraction(x-40,40));plan={'start':start,'end':end,'t':t,'color_interpolation':'sRGB','tolerance':2,'spread_method':'pad' if mode=='default' else mode};r=compare(plan,list(im.getpixel((x,10))));samples.append({'x':x,'t':t,**r})
                assert before==f.read_bytes();rows.append({'start':start,'end':end,'mode':mode,'samples':samples})
    wrong=[]
    for start,end in colors:
        pad=next(r for r in rows if r['start']==start and r['end']==end and r['mode']=='pad')
        for mode in ('repeat','reflect'):
            for sample in pad['samples']:
                if not 0<=Fraction(sample['t'])<=1:
                    plan={'start':start,'end':end,'t':sample['t'],'color_interpolation':'sRGB','tolerance':2,'spread_method':mode}
                    wrong.append(not compare(plan,sample['observed_rgb']+[255])['matched'])
    return {'cases':rows,'samples':sum(len(r['samples']) for r in rows),'matched':sum(x['matched'] for r in rows for x in r['samples']),'wrong_pad_samples_rejected':sum(wrong),'wrong_pad_samples':len(wrong)}
if __name__=='__main__':print(json.dumps(replay(),sort_keys=True,indent=2))

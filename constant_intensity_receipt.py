"""Review a constant code-value grayscale PNG against an independently approved level."""
import argparse,hashlib,io,json,math,struct
from pathlib import Path
from png_colour_receipt import inventory,bounded

def expected_level(value,bitdepth):
    if type(bitdepth) is not int or bitdepth not in (8,16):raise ValueError('unsupported bit depth')
    if type(value) not in (int,float) or (type(value) is float and not math.isfinite(value)):raise ValueError('finite code value required')
    # Explicit code-value contract, not image normalization or range inference.
    return int(max(0,min((1<<bitdepth)-1,value)))

def review(raw,width,height,bitdepth,value):
    from PIL import Image
    target=expected_level(value,bitdepth)
    if any(type(v) is not int or not 1<=v<=4096 for v in (width,height)) or width*height>1_048_576:raise ValueError('bounded dimensions required')
    meta=inventory(raw)
    w,h,d,colour,comp,filt,inter=struct.unpack('>IIBBBBB',raw[16:29])
    if min(w,h)<1 or w*h>1_048_576 or (colour,comp,filt,inter)!=(0,0,0,0) or d not in (8,16) or meta['palette_transparency']:raise ValueError('opaque noninterlaced grayscale PNG required')
    with Image.open(io.BytesIO(raw),formats=['PNG']) as im:
        if im.n_frames!=1 or im.size!=(w,h) or im.mode not in ('L','I;16','I'):raise ValueError('unsupported decoded image')
        extrema=im.getextrema()
        if not isinstance(extrema,tuple) or len(extrema)!=2:raise ValueError('invalid grayscale extrema')
        samples=im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()
        mismatches=sum(1 for sample in samples if sample!=target)
    return {'accepted':(w,h,d)==(width,height,bitdepth) and mismatches==0,'expected_level':target,
            'observed_size':[w,h],'observed_bitdepth':d,'observed_min':extrema[0],'observed_max':extrema[1],
            'different_pixels':mismatches,'output_sha256':hashlib.sha256(raw).hexdigest()}

def saturate_constant(array,bitdepth):
    import numpy as np
    if not isinstance(array,np.ndarray) or array.dtype.kind not in ('i','f') or not 1<=array.size<=1_048_576:raise ValueError('bounded signed integer or float array required')
    scalar=array.flat[0].item()
    if not np.all(array==scalar):raise ValueError('constant image required')
    level=expected_level(scalar,bitdepth)
    return np.full(array.shape,level,dtype=np.uint8 if bitdepth==8 else np.uint16)

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('duplicate plan member')
        result[k]=v
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('png',type=Path);p.add_argument('--plan-sha256',required=True);a=p.parse_args()
    try:
        raw=bounded(a.plan)
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:raise ValueError('approved plan digest')
        plan=json.loads(raw,object_pairs_hook=unique)
        if type(plan) is not dict or set(plan)!={'width','height','bitdepth','value'}:raise ValueError('explicit code-level plan required')
        r=review(bounded(a.png),**plan)
    except (OSError,ValueError,TypeError,ImportError,KeyError,struct.error,RecursionError):print(json.dumps({'status':'unavailable'}));return 2
    print(json.dumps(r,sort_keys=True));return int(not r['accepted'])
if __name__=='__main__':raise SystemExit(main())

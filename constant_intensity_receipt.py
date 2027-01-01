"""Review a constant code-value grayscale PNG against an independently approved level."""
import argparse,hashlib,json,math,struct,zlib
from pathlib import Path
from png_colour_receipt import inventory,bounded

def expected_level(value,bitdepth):
    if type(bitdepth) is not int or bitdepth not in (8,16):raise ValueError('unsupported bit depth')
    if type(value) not in (int,float) or (type(value) is float and not math.isfinite(value)):raise ValueError('finite code value required')
    # Explicit code-value contract, not image normalization or range inference.
    return int(max(0,min((1<<bitdepth)-1,value)))

def paeth(a,b,c):
    p=a+b-c;da,db,dc=abs(p-a),abs(p-b),abs(p-c)
    return a if da<=db and da<=dc else b if db<=dc else c

def decoded_stats(raw,target):
    meta=inventory(raw)
    w,h,d,colour,comp,filt,inter=struct.unpack('>IIBBBBB',raw[16:29])
    if not 1<=w<=4096 or not 1<=h<=4096 or w*h>1_048_576 or (colour,comp,filt,inter)!=(0,0,0,0) or d not in (8,16) or meta['palette_transparency']:raise ValueError('opaque noninterlaced grayscale PNG required')
    bpp=d//8;stride=w*bpp;expected=h*(stride+1)
    decoder=zlib.decompressobj();data=bytearray();pos=8
    while pos<len(raw):
        size,kind=struct.unpack_from('>I4s',raw,pos)
        if kind==b'IDAT':
            data.extend(decoder.decompress(raw[pos+8:pos+8+size],expected-len(data)+1))
            if len(data)>expected or decoder.unconsumed_tail or decoder.unused_data:raise ValueError('unexpected decoded PNG sample extent')
        pos+=size+12
    if not decoder.eof or len(data)!=expected:raise ValueError('unexpected decoded PNG sample extent')
    prev=bytearray(stride);lo=(1<<d)-1;hi=0;mismatch=0
    for y in range(h):
        off=y*(stride+1);kind=data[off];row=bytearray(data[off+1:off+1+stride])
        if kind>4:raise ValueError('unsupported PNG row filter')
        if kind:
            for i in range(stride):
                left=row[i-bpp] if i>=bpp else 0;up=prev[i];corner=prev[i-bpp] if i>=bpp else 0
                pred=left if kind==1 else up if kind==2 else (left+up)//2 if kind==3 else paeth(left,up,corner)
                row[i]=(row[i]+pred)&255
        if bpp==1:
            lo=min(lo,min(row));hi=max(hi,max(row));mismatch+=w-(row.count(target) if 0<=target<=255 else 0)
        else:
            for (sample,) in struct.iter_unpack('>H',row):
                lo=min(lo,sample);hi=max(hi,sample);mismatch+=int(sample!=target)
        prev=row
    return w,h,d,lo,hi,mismatch

def review(raw,width,height,bitdepth,value):
    target=expected_level(value,bitdepth)
    if any(type(v) is not int or not 1<=v<=4096 for v in (width,height)) or width*height>1_048_576:raise ValueError('bounded dimensions required')
    w,h,d,lo,hi,mismatches=decoded_stats(raw,target)
    return {'accepted':(w,h,d)==(width,height,bitdepth) and mismatches==0,'expected_level':target,
            'observed_size':[w,h],'observed_bitdepth':d,'observed_min':lo,'observed_max':hi,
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
    except (OSError,ValueError,TypeError,ImportError,KeyError,struct.error,zlib.error,RecursionError):print(json.dumps({'status':'unavailable'}));return 2
    print(json.dumps(r,sort_keys=True));return int(not r['accepted'])
if __name__=='__main__':raise SystemExit(main())

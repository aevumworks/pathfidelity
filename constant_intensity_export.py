"""Create a new reference grayscale PNG from a pinned code-value plan."""
import argparse,binascii,hashlib,json,os,struct,tempfile,zlib
from pathlib import Path
from constant_intensity_receipt import expected_level,review,unique
from png_colour_receipt import bounded,SIGNATURE

def chunk(kind,data):
    return struct.pack('>I',len(data))+kind+data+struct.pack('>I',binascii.crc32(kind+data)&0xffffffff)

def encode(width,height,bitdepth,value):
    level=expected_level(value,bitdepth)
    if any(type(v) is not int or not 1<=v<=4096 for v in (width,height)) or width*height>1_048_576:
        raise ValueError('bounded dimensions required')
    # Explicit filter-zero grayscale scanlines; no image normalization.
    row=b'\x00'+level.to_bytes(bitdepth//8,'big')*width
    png=SIGNATURE+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,bitdepth,0,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(row*height))+chunk(b'IEND',b'')
    receipt=review(png,width,height,bitdepth,value)
    if not receipt['accepted']:raise ValueError('generated reference failed independent sample readback')
    return png,receipt

def publish(path,raw):
    fd,name=tempfile.mkstemp(prefix='.gray-reference-',dir=path.parent);stage=Path(name)
    try:
        with os.fdopen(fd,'wb') as f:f.write(raw)
        if stage.read_bytes()!=raw:raise OSError('staged file differs')
        os.link(stage,path)
    finally:stage.unlink(missing_ok=True)

def deliver(plan_path,pin,out):
    raw=bounded(plan_path)
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('approved plan digest')
    plan=json.loads(raw,object_pairs_hook=unique)
    if type(plan) is not dict or set(plan)!={'width','height','bitdepth','value'}:raise ValueError('explicit code-value plan required')
    png,result=encode(**plan)
    publish(out,png);return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('--plan-sha256',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    try:r=deliver(a.plan,a.plan_sha256,a.out)
    except (OSError,ValueError,TypeError,struct.error,zlib.error,RecursionError):print(json.dumps({'status':'unavailable'}));return 2
    print(json.dumps(r,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())

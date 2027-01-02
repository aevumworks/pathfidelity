"""Create and independently accept a new RGB PNG exact crop."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from raster_crop_receipt import geometry

MAX_BYTES=8_000_000

def read(path,pin=None):
    with Path(path).open("rb") as f:raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError("file budget")
    if pin is not None and hashlib.sha256(raw).hexdigest()!=pin:
        raise ValueError("approved source/plan mismatch")
    return raw

def decode(raw):
    from PIL import Image
    if len(raw)<33 or raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[12:16]!=b"IHDR" or raw[24:26]!=b"\x08\x02":
        raise ValueError("8-bit truecolor PNG required")
    with Image.open(io.BytesIO(raw),formats=["PNG"]) as im:
        if im.mode!="RGB" or "transparency" in im.info or im.n_frames!=1 or not 1<=im.width<=512 or not 1<=im.height<=512:
            raise ValueError("single 8-bit RGB PNG within size budget required")
        return im.copy()

def accept(plan,source,delivered):
    a,b=decode(source),decode(delivered)
    w,h,x,y=geometry(plan,*a.size)
    if b.size!=(w,h):return {"matched":False,"expected_size":[w,h],"actual_size":list(b.size),"mismatched_pixels":None}
    raw=a.tobytes();stride=3*a.width
    expected=b"".join(raw[(y+j)*stride+3*x:(y+j)*stride+3*(x+w)] for j in range(h))
    observed=b.tobytes()
    errors=sum(expected[i:i+3]!=observed[i:i+3] for i in range(0,len(expected),3))
    return {"matched":not errors,"expected_size":[w,h],"actual_size":list(b.size),"mismatched_pixels":errors}

def produce(plan,source,path):
    a=decode(source)
    w,h,x,y=geometry(plan,*a.size)
    candidate=a.crop((x,y,x+w,y+h))
    out=io.BytesIO();candidate.save(out,format="PNG")
    payload=out.getvalue()
    if not accept(plan,source,payload)["matched"]:raise ValueError("prepublication crop differs")
    with Path(path).open("xb") as f:f.write(payload)
    return accept(plan,source,read(path))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["produce","accept"]);p.add_argument("plan");p.add_argument("plan_sha256");p.add_argument("source");p.add_argument("source_sha256");p.add_argument("output");a=p.parse_args()
    try:
        plan=json.loads(read(a.plan,a.plan_sha256));source=read(a.source,a.source_sha256)
        r=produce(plan,source,a.output) if a.mode=="produce" else accept(plan,source,read(a.output))
    except (OSError,ValueError,TypeError,KeyError,ImportError) as exc:p.exit(2,f"Crop evidence unavailable: {exc}\n")
    print(json.dumps(r,sort_keys=True));raise SystemExit(int(not r["matched"]))


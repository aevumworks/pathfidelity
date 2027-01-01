"""Produce an exact solid-color straight-alpha PNG from approved coverage."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from solid_text_alpha_receipt import read,verify,MAX_PIXELS

def make_png(raw,color,pin):
    from PIL import Image
    if hashlib.sha256(raw).hexdigest()!=pin or len(color)!=3 or any(type(c) is not int or not 0<=c<=255 for c in color):
        raise ValueError("approved mask and explicit RGB required")
    try:
        with Image.open(io.BytesIO(raw),formats=["PNG"]) as mask:
            if mask.mode!="L" or mask.n_frames!=1 or "transparency" in mask.info or mask.width*mask.height>MAX_PIXELS:
                raise ValueError("single opaque grayscale coverage required")
            out=Image.new("RGBA",mask.size,tuple(color)+(255,));out.putalpha(mask)
            stream=io.BytesIO();out.save(stream,format="PNG")
    except Image.DecompressionBombError:raise ValueError("pixel budget")
    data=stream.getvalue();receipt=verify(raw,data,color,pin)
    if not receipt["matched"]:raise ValueError("generated paint did not verify")
    return data,receipt

def deliver(data,path):
    fd,temp=tempfile.mkstemp(prefix=".solid-ink-",suffix=".png",dir=Path(path).parent)
    try:
        with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.link(temp,path) # atomic no-replace on a compatible local filesystem
    finally:
        os.unlink(temp)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mask");p.add_argument("--out",required=True);p.add_argument("--rgb",nargs=3,type=int,required=True);p.add_argument("--require-mask-sha256",required=True);a=p.parse_args()
    try:data,r=make_png(read(a.mask),a.rgb,a.require_mask_sha256);deliver(data,a.out)
    except (ValueError,OSError,ImportError):p.exit(2,"No verified output delivered\n")
    print(json.dumps(r,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())

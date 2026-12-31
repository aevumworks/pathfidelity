"""Produce a verified packed premultiplied BGRA overlay, without overwrite."""
import argparse
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import tempfile
from raw_bgra_receipt import review

@lru_cache(maxsize=2)
def tables(policy):
    if policy not in ("floor","nearest"):raise ValueError("explicit rounding")
    offset=127 if policy=="nearest" else 0
    return tuple(bytes((c*a+offset)//255 for c in range(256)) for a in range(256))

def convert(source,width,height,policy,*,block_pixels=4096):
    if type(width) is not int or type(height) is not int or width<1 or height<1 or width*height>4_000_000 or len(source)!=width*height*4:
        raise ValueError("packed input dimensions")
    if type(block_pixels) is not int or block_pixels<1:raise ValueError("block size")
    lut=tables(policy);out=bytearray(len(source))
    def block(at,end):
        alpha=source[at+3:end:4];first=alpha[0]
        if alpha.count(first)==len(alpha):
            table=lut[first]
            out[at:end:4]=source[at+2:end:4].translate(table)
            out[at+1:end:4]=source[at+1:end:4].translate(table)
            out[at+2:end:4]=source[at:end:4].translate(table)
            out[at+3:end:4]=alpha
        elif end-at>1024:
            for start in range(at,end,1024):block(start,min(start+1024,end))
        else:
            for i in range(at,end,4):
                a=source[i+3];table=lut[a]
                out[i]=table[source[i+2]];out[i+1]=table[source[i+1]]
                out[i+2]=table[source[i]];out[i+3]=a
    for at in range(0,len(source),4*block_pixels):block(at,min(at+4*block_pixels,len(source)))
    return bytes(out)

def publish(source,destination,width,height,policy,pin):
    with source.open("rb") as f:raw=f.read(16_000_001)
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError("approved source mismatch")
    rendered=convert(raw,width,height,policy)
    report=review(raw,rendered,width,height,policy)
    if not report["match"]:raise ValueError("independent receipt failed")
    stage=None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent,prefix=".bgra-stage-",delete=False) as f:
            stage=Path(f.name);f.write(rendered);f.flush();os.fsync(f.fileno())
        if stage.read_bytes()!=rendered:raise ValueError("stage write mismatch")
        os.link(stage,destination)  # same filesystem; fail if destination exists
    finally:
        if stage is not None:stage.unlink(missing_ok=True)
    return {**report,"output_sha256":hashlib.sha256(rendered).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("destination",type=Path)
    p.add_argument("--width",type=int,required=True);p.add_argument("--height",type=int,required=True)
    p.add_argument("--rounding",choices=("floor","nearest"),required=True)
    p.add_argument("--require-source-sha256",required=True);a=p.parse_args()
    try:r=publish(a.source,a.destination,a.width,a.height,a.rounding,a.require_source_sha256)
    except (ValueError,OSError):p.exit(2,"overlay not published\n")
    print(json.dumps(r,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())

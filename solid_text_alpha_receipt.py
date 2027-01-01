"""Check straight RGBA paint against an approved grayscale solid-ink coverage mask."""
import argparse
import hashlib
import io
import json
from pathlib import Path

MAX_BYTES=32*1024*1024
MAX_PIXELS=16_000_000

def review(mask,rgba,color):
    if type(mask) is not bytes or type(rgba) is not bytes or not 1<=len(mask)<=MAX_PIXELS or len(rgba)!=4*len(mask):
        raise ValueError("bounded pixel planes required")
    if len(color)!=3 or any(type(c) is not int or not 0<=c<=255 for c in color):raise ValueError("explicit RGB8 ink required")
    if not any(mask):raise ValueError("empty coverage mask")
    alpha=paint=edge=darkened=0
    expected=bytes(color)
    for i,m in enumerate(mask):
        j=i*4;a=rgba[j+3]
        alpha+=a!=m
        if m and a:
            p=rgba[j:j+3];bad=p!=expected
            paint+=bad
            if 0<m<255:
                edge+=bad
                darkened+=bad and all(v<=c for v,c in zip(p,color))
    return {"matched":not(alpha or paint),"alpha_mismatch_pixels":alpha,"visible_paint_mismatch_pixels":paint,
            "edge_paint_mismatch_pixels":edge,"edge_darkened_pixels":darkened,"pixels":len(mask)}

def read(path):
    with Path(path).open("rb") as f:raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError("file budget")
    return raw

def verify(mask,rgba,color,pin):
    from PIL import Image
    if hashlib.sha256(mask).hexdigest()!=pin:raise ValueError("approved coverage pin")
    try:
        with Image.open(io.BytesIO(mask),formats=["PNG"]) as a, Image.open(io.BytesIO(rgba),formats=["PNG"]) as b:
            if a.mode!="L" or b.mode!="RGBA" or a.size!=b.size or a.n_frames!=1 or b.n_frames!=1 or "transparency" in a.info or a.width*a.height>MAX_PIXELS:
                raise ValueError("matching single L and RGBA PNGs required")
            r=review(a.tobytes(),b.tobytes(),color)
    except Image.DecompressionBombError:raise ValueError("pixel budget")
    return {**r,"approved_sha256":pin,"delivered_sha256":hashlib.sha256(rgba).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("mask");p.add_argument("delivered");p.add_argument("--rgb",type=int,nargs=3,required=True);p.add_argument("--require-mask-sha256",required=True);a=p.parse_args()
    try:r=verify(read(a.mask),read(a.delivered),a.rgb,a.require_mask_sha256)
    except (ValueError,OSError,ImportError):p.exit(2,"Solid ink alpha evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matched"])
if __name__=="__main__":raise SystemExit(main())

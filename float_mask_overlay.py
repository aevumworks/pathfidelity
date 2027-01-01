"""Exact binary mask replacement on an existing float32 raster."""
import hashlib,io,math,struct
MAX_PIXELS=16_000_000
MAX_BYTES=64*1024*1024

def review(source,mask,delivered,ink):
    if not 1<=len(mask)<=MAX_PIXELS or len(source)!=4*len(mask) or len(delivered)!=len(source) or set(mask)-{0,255} or 255 not in mask:raise ValueError("binary nonempty mask and aligned float32 bytes required")
    value=struct.pack("=f",ink)
    if not math.isfinite(struct.unpack("=f",value)[0]):raise ValueError("finite float32 ink required")
    inside=outside=0
    for i,m in enumerate(mask):
        a=i*4;b=a+4
        if delivered[a:b]!=(value if m else source[a:b]):
            if m:inside+=1
            else:outside+=1
    return {"matched":not(inside or outside),"inside_mismatch":inside,"outside_mismatch":outside,"paint_pixels":mask.count(255)}

def decode(raw,mode,formats):
    from PIL import Image
    if len(raw)>MAX_BYTES:raise ValueError("file budget")
    try:
        with Image.open(io.BytesIO(raw),formats=formats) as im:
            if im.mode!=mode or im.n_frames!=1 or im.width*im.height>MAX_PIXELS or "transparency" in im.info:raise ValueError("single aligned image required")
            return im.copy()
    except Image.DecompressionBombError:raise ValueError("pixel budget")

def inspect(source,mask,delivered,ink,source_pin,mask_pin):
    if hashlib.sha256(source).hexdigest()!=source_pin or hashlib.sha256(mask).hexdigest()!=mask_pin:raise ValueError("approved source/mask pin")
    a=decode(source,"F",["TIFF"]);m=decode(mask,"L",["PNG"]);b=decode(delivered,"F",["TIFF"])
    if a.size!=m.size or a.size!=b.size:raise ValueError("dimensions")
    return review(a.tobytes(),m.tobytes(),b.tobytes(),ink)

def apply_mask(source,mask,ink):
    if source.mode!="F" or mask.mode!="L" or source.size!=mask.size:raise ValueError("aligned F and L required")
    out=source.copy();out.paste(ink,(0,0,*source.size),mask)
    if not review(source.tobytes(),mask.tobytes(),out.tobytes(),ink)["matched"]:raise ValueError("replacement differs")
    return out

if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source");p.add_argument("mask");p.add_argument("delivered");p.add_argument("--ink",type=float,required=True);p.add_argument("--require-source-sha256",required=True);p.add_argument("--require-mask-sha256",required=True);a=p.parse_args()
    def read(path):
        with Path(path).open("rb") as f:raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("file budget")
        return raw
    try:r=inspect(*(read(x) for x in (a.source,a.mask,a.delivered)),a.ink,a.require_source_sha256,a.require_mask_sha256)
    except (ValueError,OSError,ImportError,OverflowError):p.exit(2,"Float overlay evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));raise SystemExit(int(not r["matched"]))

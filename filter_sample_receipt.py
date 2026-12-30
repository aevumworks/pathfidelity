"""Reference RGB interior sample for opaque, constant SVG component transfer."""
from fractions import Fraction
import argparse,json,re
from pathlib import Path

def decode_srgb(x):return x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4
def encode_srgb(x):return x*12.92 if x<=0.0031308 else 1.055*x**(1/2.4)-0.055

def expected(color,slope,mode):
    if type(color) is not str or not re.fullmatch(r"#[0-9a-fA-F]{6}",color):
        raise ValueError("explicit opaque RGB required")
    if slope not in ("1/2","3/4") or mode not in ("sRGB","linearRGB"):
        raise ValueError("supported resolved filter slope and interpolation required")
    scale=float(Fraction(slope))
    out=[]
    for i in (1,3,5):
        x=int(color[i:i+2],16)/255
        y=x*scale if mode=="sRGB" else encode_srgb(decode_srgb(x)*scale)
        out.append(int(max(0,min(1,y))*255+0.5))
    return out+[255]

def review(color,slope,mode,observed):
    if not isinstance(observed,list) or len(observed)!=4 or any(type(x) is not int or not 0<=x<=255 for x in observed):
        raise ValueError("8-bit RGBA sample required")
    target=expected(color,slope,mode)
    error=[abs(x-y) for x,y in zip(target,observed)]
    return {"expected_rgba":target,"observed_rgba":observed,"max_rgb_error":max(error[:3]),
            "matched":max(error[:3])<=2 and error[3]==0}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan",type=Path);p.add_argument("observed",type=Path);a=p.parse_args()
    def read(path):
        with path.open("rb") as f:b=f.read(8193)
        if len(b)>8192:raise ValueError("bounded sample")
        return json.loads(b)
    try:
        d=read(a.plan)
        if type(d) is not dict or set(d)!={"color","slope","mode"}:raise ValueError("exact plan fields")
        r=review(d["color"],d["slope"],d["mode"],read(a.observed))
    except (ValueError,TypeError,OSError,RecursionError):p.exit(2,"filter sample unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matched"])
if __name__=="__main__":raise SystemExit(main())

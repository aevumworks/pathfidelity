"""Verify raw 8-bit premultiplied BGRA against approved straight RGBA."""
import argparse,hashlib,json
from pathlib import Path

def review(source,output,width,height,policy):
    if type(width) is not int or type(height) is not int or width<1 or height<1 or width*height>4_000_000:
        raise ValueError("bounded explicit dimensions")
    if len(source)!=width*height*4 or len(output)!=len(source):
        raise ValueError("packed RGBA/BGRA length")
    if policy not in ("floor","nearest"):raise ValueError("explicit rounding required")
    offset=127 if policy=="nearest" else 0
    alpha=rgb=maximum=0;first=None
    for i in range(0,len(source),4):
        r,g,b,a=source[i:i+4];got=output[i:i+4]
        expected=((b*a+offset)//255,(g*a+offset)//255,(r*a+offset)//255)
        error=max(abs(x-y) for x,y in zip(expected,got[:3]))
        alpha+=got[3]!=a;rgb+=error!=0;maximum=max(maximum,error)
        if first is None and (error or got[3]!=a):first={"x":(i//4)%width,"y":(i//4)//width}
    return {"match":not alpha and not rgb,"pixels":width*height,
            "alpha_mismatch_pixels":alpha,"rgb_mismatch_pixels":rgb,"max_rgb_error":maximum,"first_difference":first}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--width",type=int,required=True);p.add_argument("--height",type=int,required=True)
    p.add_argument("--rounding",choices=("floor","nearest"),required=True)
    p.add_argument("--require-source-sha256",required=True);a=p.parse_args()
    try:
        def read(path):
            with path.open("rb") as f:return f.read(16_000_001)
        source=read(a.source)
        if hashlib.sha256(source).hexdigest()!=a.require_source_sha256:raise ValueError("source pin")
        r=review(source,read(a.output),a.width,a.height,a.rounding)
    except (OSError,ValueError,TypeError):p.exit(2,"raw overlay evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["match"])
if __name__=="__main__":raise SystemExit(main())

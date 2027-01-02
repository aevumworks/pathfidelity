"""Verify exact P3 raster crop pixels under declared decimal rounding policy."""
import argparse
from decimal import Decimal,ROUND_DOWN,ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import re


def ppm(raw):
    if len(raw)>8_000_000:raise ValueError("bounded plain P3 required")
    tokens=b" ".join(line.split(b"#",1)[0] for line in raw.splitlines()).split()
    if len(tokens)<4 or tokens[0]!=b"P3" or tokens[3]!=b"255":
        raise ValueError("plain 8-bit P3 raster required")
    w,h=map(int,tokens[1:3])
    if not 1<=w<=512 or not 1<=h<=512 or len(tokens)!=4+3*w*h:
        raise ValueError("bounded complete raster required")
    return w,h,bytes(map(int,tokens[4:]))


def geometry(plan,sw,sh):
    if set(plan)!={"width","height","x","y","size_policy","offset_policy"}:
        raise ValueError("explicit crop plan required")
    modes={"nearest-away":ROUND_HALF_UP,"toward-zero":ROUND_DOWN}
    def rounded(field,policy):
        value=plan[field]
        if not isinstance(value,str) or not re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,8})?",value):
            raise ValueError("nonnegative decimal geometry required")
        if policy not in modes:raise ValueError("explicit rounding policy required")
        return int(Decimal(value).to_integral_value(rounding=modes[policy]))
    w,h=(rounded(k,plan["size_policy"]) for k in ("width","height"))
    x,y=(rounded(k,plan["offset_policy"]) for k in ("x","y"))
    if not (1<=w<=sw and 1<=h<=sh and x+w<=sw and y+h<=sh):
        raise ValueError("crop must lie inside source raster")
    return w,h,x,y


def review(plan,source,delivered):
    sw,sh,pixels=ppm(source)
    w,h,x,y=geometry(plan,sw,sh)
    dw,dh,out=ppm(delivered)
    if (dw,dh)!=(w,h):
        return {"matched":False,"expected_size":[w,h],"observed_size":[dw,dh],
                "expected_origin":[x,y],"mismatched_pixels":None}
    expected=b"".join(pixels[3*((y+j)*sw+x):3*((y+j)*sw+x+w)] for j in range(h))
    mismatches=sum(expected[i:i+3]!=out[i:i+3] for i in range(0,len(expected),3))
    return {"matched":not mismatches,"expected_size":[w,h],"observed_size":[dw,dh],
            "expected_origin":[x,y],"mismatched_pixels":mismatches}


def pinned(path,digest):
    data=Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest()!=digest:raise ValueError("approved input pin differs")
    return data


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan");p.add_argument("plan_sha256");p.add_argument("source");p.add_argument("source_sha256");p.add_argument("delivered");a=p.parse_args()
    try:r=review(json.loads(pinned(a.plan,a.plan_sha256)),pinned(a.source,a.source_sha256),Path(a.delivered).read_bytes())
    except (OSError,ValueError,KeyError,TypeError) as exc:p.exit(2,f"Crop evidence unavailable: {exc}\n")
    print(json.dumps(r,sort_keys=True));raise SystemExit(int(not r["matched"]))

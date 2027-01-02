"""Read-only marker raster acceptance for explicit fractional offset policies."""
import argparse
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import re


def expected_position(plan):
    if set(plan)!={"size","x","y","policy"}:raise ValueError("explicit offset plan required")
    size=plan["size"]
    if type(size) is not int or not 3<=size<=101 or size%2==0:raise ValueError("bounded odd square required")
    policy={"nearest-away":ROUND_HALF_UP,"toward-zero":ROUND_DOWN}.get(plan["policy"])
    if policy is None:raise ValueError("explicit rounding policy")
    def position(value):
        if not isinstance(value,str) or not re.fullmatch(r"[+-]?[0-9]{1,3}(?:\.[0-9]{1,8})?",value):
            raise ValueError("decimal offset string required")
        index=size//2+int(Decimal(value).to_integral_value(rounding=policy))
        if not 0<=index<size:raise ValueError("marker outside canvas")
        return index
    return size,position(plan["x"]),position(plan["y"])


def read_marker(raw):
    if len(raw)>1_000_000:raise ValueError("PPM byte budget")
    tokens=b" ".join(line.split(b"#",1)[0] for line in raw.splitlines()).split()
    if len(tokens)<4 or tokens[0]!=b"P3" or tokens[3]!=b"255":raise ValueError("plain 8-bit PPM required")
    w,h=map(int,tokens[1:3])
    if w!=h or not 3<=w<=101 or len(tokens)!=4+w*h*3:raise ValueError("unexpected raster size")
    pixels=[tuple(map(int,tokens[i:i+3])) for i in range(4,len(tokens),3)]
    if any(p not in ((0,0,0),(255,255,255)) for p in pixels):raise ValueError("binary diagnostic raster required")
    white=[i for i,p in enumerate(pixels) if p==(255,255,255)]
    if len(white)!=1:raise ValueError("exactly one marker required")
    return w,white[0]%w,white[0]//w


def review(plan,raw):
    expected=expected_position(plan)
    actual=read_marker(raw)
    return {"matched":expected==actual,"expected":list(expected),"actual":list(actual)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan");p.add_argument("sha256");p.add_argument("ppm");a=p.parse_args()
    try:
        raw=Path(a.plan).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.sha256:raise ValueError("approved plan mismatch")
        r=review(json.loads(raw),Path(a.ppm).read_bytes())
    except (ValueError,TypeError,OSError) as exc:p.exit(2,f"Raster evidence unavailable: {exc}\n")
    print(json.dumps(r,sort_keys=True));raise SystemExit(int(not r["matched"]))

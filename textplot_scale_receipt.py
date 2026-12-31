"""Map finite binary64 samples to an explicit integer plot grid exactly."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

def binary(value):
    if not isinstance(value,str) or not 1<=len(value)<=64:raise ValueError("bounded binary64 decimal string")
    v=float(value)
    if not math.isfinite(v):raise ValueError("finite sample required")
    return Fraction.from_float(v)

def positions(plan):
    if not isinstance(plan,dict) or set(plan)!={"range","points","height"}:raise ValueError("plan fields")
    if not isinstance(plan["range"],list) or len(plan["range"])!=2:raise ValueError("range bounds")
    lo,hi=map(binary,plan["range"])
    h=plan["height"];points=plan["points"]
    if lo>=hi or type(h) is not int or not 2<=h<=1000000 or not isinstance(points,list) or not 1<=len(points)<=100000:
        raise ValueError("range, grid or roster")
    out=[]
    for value in points:
        x=binary(value)
        if not lo<=x<=hi:raise ValueError("sample outside approved range")
        out.append(round((x-lo)*(h-1)/(hi-lo)))
    return out

def review(plan,observed):
    expected=positions(plan)
    if not isinstance(observed,list) or len(observed)!=len(expected):raise ValueError("observation roster")
    if any(x is not None and type(x) is not int for x in observed):raise ValueError("integer index or null")
    diff=[i for i,(a,b) in enumerate(zip(expected,observed)) if a!=b]
    return {"match":not diff,"different_indices":diff,"missing_points":sum(x is None for x in observed),"expected":expected}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path);p.add_argument("observed",type=Path,nargs="?");p.add_argument("--require-plan-sha256",required=True);a=p.parse_args()
    try:
        with a.plan.open("rb") as f:raw=f.read(8*1024*1024+1)
        if len(raw)>8*1024*1024 or hashlib.sha256(raw).hexdigest()!=a.require_plan_sha256:raise ValueError("plan pin")
        plan=json.loads(raw)
        if a.observed is None:
            print(json.dumps(positions(plan)));return 0
        with a.observed.open("rb") as f:obs=f.read(8*1024*1024+1)
        if len(obs)>8*1024*1024:raise ValueError("observation budget")
        r=review(plan,json.loads(obs))
    except (OSError,ValueError,TypeError,ArithmeticError):p.exit(2,"position evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["match"])
if __name__=="__main__":raise SystemExit(main())

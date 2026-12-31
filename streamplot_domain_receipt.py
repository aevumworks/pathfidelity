"""Verify an approved color-normalization domain, not raster or color-map fidelity."""
import argparse
import hashlib
import json
import math
from pathlib import Path

MAX_VALUES=100000
MAX_BYTES=4*1024*1024

def hexfloat(token):
    if type(token) is not str or not 1<=len(token)<=32:raise ValueError("canonical binary64 hex required")
    v=float.fromhex(token)
    if not math.isfinite(v) or v.hex()!=token:raise ValueError("finite canonical binary64 required")
    return v

def expected(plan):
    if type(plan) is not dict or set(plan)!={"normalization","values_hex","vmin_hex","vmax_hex"} or plan["normalization"] not in ("linear","log"):raise ValueError("explicit normalization policy")
    values=plan["values_hex"]
    if type(values) is not list or not 1<=len(values)<=MAX_VALUES:raise ValueError("bounded grid")
    nums=[hexfloat(x) for x in values]
    lo=min(nums) if plan["vmin_hex"] is None else hexfloat(plan["vmin_hex"])
    hi=max(nums) if plan["vmax_hex"] is None else hexfloat(plan["vmax_hex"])
    if lo>hi or (plan["normalization"]=="log" and min(lo,min(nums))<=0):raise ValueError("invalid declared domain")
    return {"normalization":plan["normalization"],"vmin_hex":lo.hex(),"vmax_hex":hi.hex()}

def capture(norm,arrow_rgba):
    """Capture the actual line artist's normalization and arrow diagnostics."""
    names={"Normalize":"linear","LogNorm":"log"}
    kind=names.get(type(norm).__name__)
    if kind is None:raise ValueError("unsupported normalization class")
    colors=[tuple(float(v) for v in color) for color in arrow_rgba]
    if len(colors)>MAX_VALUES or any(len(c)!=4 or any(not math.isfinite(v) or not 0<=v<=1 for v in c) for c in colors):
        raise ValueError("bounded RGBA diagnostics")
    return {"normalization":kind,"vmin_hex":None if norm.vmin is None else float(norm.vmin).hex(),
        "vmax_hex":None if norm.vmax is None else float(norm.vmax).hex(),"arrow_count":len(colors),"distinct_arrow_colors":len(set(colors))}

def review(plan,observed):
    want=expected(plan)
    if type(observed) is not dict or set(observed)!=set(want)|{"arrow_count","distinct_arrow_colors"}:raise ValueError("explicit observation")
    n,k=observed["arrow_count"],observed["distinct_arrow_colors"]
    if type(n) is not int or type(k) is not int or not 0<=k<=n<=MAX_VALUES or (n>0 and k==0):raise ValueError("arrow roster")
    if observed["normalization"] not in ("linear","log"):raise ValueError("normalization class")
    for key in ("vmin_hex","vmax_hex"):
        if observed[key] is not None:hexfloat(observed[key])
    matches={"normalization":want["normalization"]==observed["normalization"]}
    for key in ("vmin_hex","vmax_hex"):
        matches[key]=observed[key] is not None and hexfloat(want[key])==hexfloat(observed[key])
    return {"matched":all(matches.values()),"axes":matches,"expected":want,"observed":observed,
        "collapsed_domain":observed["vmin_hex"] is not None and observed["vmax_hex"] is not None and hexfloat(observed["vmin_hex"])==hexfloat(observed["vmax_hex"]),
        "arrow_colors_are_diagnostic":True}

def read(path):
    with path.open("rb") as f:raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError("file budget")
    return raw

def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError("duplicate key")
        result[k]=v
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("approved",type=Path);p.add_argument("observed",type=Path);p.add_argument("--require-approved-sha256",required=True);a=p.parse_args(argv)
    try:
        raw=read(a.approved)
        if hashlib.sha256(raw).hexdigest()!=a.require_approved_sha256:raise ValueError("plan pin")
        out=review(json.loads(raw,object_pairs_hook=unique),json.loads(read(a.observed),object_pairs_hook=unique))
    except (OSError,ValueError,TypeError,OverflowError) as exc:
        print(json.dumps({"status":"unavailable","reason":type(exc).__name__}));return 2
    print(json.dumps(out,sort_keys=True));return 0 if out["matched"] else 1
if __name__=="__main__":raise SystemExit(main())

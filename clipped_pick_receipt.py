"""Validate ordered intersections for declared camera-parallel plane samples."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def expected(case):
    near,far=case["near"],case["far"]
    if any(type(x) not in (int,float) or not math.isfinite(x) for x in (near,far)) or near>=far:
        raise ValueError("finite ordered camera depth range")
    planes=case["planes"]
    if not isinstance(planes,dict) or not planes or len(planes)>4096:
        raise ValueError("bounded plane names and depths")
    for name,depth in planes.items():
        if (type(name) is not str or not name or type(depth) not in (int,float)
            or not math.isfinite(depth) or depth in (near,far)):
            raise ValueError("finite plane depths away from exact clip boundaries")
    retained=[(depth,name) for name,depth in planes.items() if near<depth<far]
    if len({depth for depth,_ in retained})!=len(retained):
        raise ValueError("depth ties outside this declared order contract")
    return [name for _,name in sorted(retained)]


def review(plan,observed):
    if not isinstance(plan,dict) or not plan or len(plan)>4096 or not isinstance(observed,dict):
        raise ValueError("bounded case roster")
    if plan.keys()!=observed.keys():
        raise ValueError("case roster mismatch")
    wrong=[key for key,case in plan.items() if expected(case)!=observed[key]]
    return {"matched":not wrong,"cases":len(plan),"wrong":wrong}


def unique(pairs):
    out={}
    for key,value in pairs:
        if key in out:raise ValueError("duplicate JSON key")
        out[key]=value
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("observed",type=Path)
    p.add_argument("--plan-sha256",required=True)
    a=p.parse_args()
    try:
        raw=a.plan.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:
            raise ValueError("approved plan digest")
        result=review(json.loads(raw,object_pairs_hook=unique),json.loads(a.observed.read_bytes(),object_pairs_hook=unique))
    except (ValueError,TypeError,OSError,KeyError):
        p.exit(2,"invalid picking evidence\n")
    print(json.dumps(result,sort_keys=True))
    return int(not result["matched"])


if __name__=="__main__":
    raise SystemExit(main())

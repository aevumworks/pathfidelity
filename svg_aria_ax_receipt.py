"""Compare a captured root accessibility node to an explicitly approved tuple."""
import argparse
import hashlib
import json
from pathlib import Path

FIELDS=("ignored","role","name","description")
def validate(row):
    if not isinstance(row,dict) or set(row)!=set(FIELDS) or type(row["ignored"]) is not bool:
        raise ValueError("explicit AX tuple")
    if any(row[k] is not None and (not isinstance(row[k],str) or len(row[k])>4096) for k in FIELDS[1:]):
        raise ValueError("bounded AX strings or null")
def review(plan,observed):
    validate(plan);validate(observed)
    different=[k for k in FIELDS if plan[k]!=observed[k]]
    return {"match":not different,"different_fields":different}
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError("duplicate JSON field")
        d[k]=v
    return d
def read(path):
    with path.open("rb") as f:raw=f.read(1024*1024+1)
    if len(raw)>1024*1024:raise ValueError("input bound")
    return raw
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path);p.add_argument("observed",type=Path)
    p.add_argument("--require-plan-sha256",required=True);p.add_argument("--variant")
    a=p.parse_args()
    try:
        raw=read(a.plan)
        if hashlib.sha256(raw).hexdigest()!=a.require_plan_sha256:raise ValueError("plan pin")
        obs=json.loads(read(a.observed),object_pairs_hook=unique)
        if a.variant is not None:
            obs=obs["rows"][a.variant]["observed"]
        result=review(json.loads(raw,object_pairs_hook=unique),obs)
    except (OSError,ValueError,TypeError,KeyError):p.exit(2,"AX evidence unavailable\n")
    print(json.dumps(result,sort_keys=True));return int(not result["match"])
if __name__=="__main__":raise SystemExit(main())

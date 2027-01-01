"""Exact radial image-coordinate displacement for an explicitly approved creative lens grid."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

NUM=re.compile(r"-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE]([+-]?[0-9]+))?\Z")


def number(value):
    if type(value) is int and abs(value)<=10**12:return Fraction(value)
    m=NUM.fullmatch(value) if type(value) is str and len(value)<=48 else None
    if not m or (m.group(1) and abs(int(m.group(1)))>20):raise ValueError("bounded decimal")
    v=Fraction(value)
    if abs(v)>10**12:raise ValueError("bounded value")
    return v


def rows(items):
    if type(items) is not list or not 1<=len(items)<=4096:raise ValueError("bounded point roster")
    out={}
    for row in items:
        if type(row) is not dict or set(row)!={"id","xy"} or type(row["id"]) is not str or not row["id"] or len(row["id"])>128 or row["id"] in out:
            raise ValueError("unique point IDs")
        xy=row["xy"]
        if type(xy) is not list or len(xy)!=2:raise ValueError("two coordinates required")
        out[row["id"]]=tuple(number(x) for x in xy)
    return out


def expected(plan):
    if type(plan) is not dict or set(plan)!={"fx","fy","cx","cy","k","atol","points"}:
        raise ValueError("explicit normalized radial image grid contract")
    fx,fy,cx,cy,tol=(number(plan[k]) for k in ("fx","fy","cx","cy","atol"))
    if fx<=0 or fy<=0 or tol<0 or type(plan["k"]) is not list or len(plan["k"])!=3:
        raise ValueError("positive pixel scales and three radial coefficients")
    k1,k2,k3=map(number,plan["k"])
    wanted={}
    for ident,(u,v) in rows(plan["points"]).items():
        x,y=(u-cx)/fx,(v-cy)/fy
        r2=x*x+y*y
        if r2>4:raise ValueError("bounded normalized image grid")
        factor=1+r2*(k1+r2*(k2+r2*k3))
        wanted[ident]=(cx+fx*x*factor,cy+fy*y*factor)
    return wanted,tol


def review(plan,actual):
    wanted,tol=expected(plan)
    if type(actual) is not dict or set(actual)!={"points"}:raise ValueError("observed image grid")
    got=rows(actual["points"])
    changed=[];maximum=Fraction(0)
    for ident,(x,y) in wanted.items():
        if ident not in got:continue
        u,v=got[ident]
        delta=max(abs(x-u),abs(y-v));maximum=max(maximum,delta)
        if delta>tol:changed.append(ident)
    missing=sorted(wanted.keys()-got.keys());extra=sorted(got.keys()-wanted.keys())
    return {"matched":not (missing or extra or changed),"missing":missing,"extra":extra,
            "different":changed,"max_axis_error":str(maximum)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path);p.add_argument("actual",type=Path)
    p.add_argument("--plan-sha256",required=True);a=p.parse_args()
    def read(path):
        with path.open("rb") as f:raw=f.read(1024*1024+1)
        if len(raw)>1024*1024:raise ValueError("byte budget")
        return raw
    def unique(pairs):
        r={}
        for k,v in pairs:
            if k in r:raise ValueError("duplicate key")
            r[k]=v
        return r
    def invalid(_):raise ValueError("invalid number")
    try:
        raw=read(a.plan)
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:raise ValueError("plan pin")
        load=lambda b:json.loads(b,parse_float=str,parse_constant=invalid,object_pairs_hook=unique)
        r=review(load(raw),load(read(a.actual)))
    except (ValueError,TypeError,OSError,RecursionError):p.exit(2,"radial image grid unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matched"])


if __name__=="__main__":raise SystemExit(main())

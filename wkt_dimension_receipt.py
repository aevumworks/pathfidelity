"""Explicit add-missing-Z contract for finite simple WKT points and lines."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import re

HEADER=re.compile(r"^(POINT|LINESTRING)(?:[ \t]+(ZM|Z|M))?[ \t]*\(([^()]*)\)$",re.I)
NUM=re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?")

def num(s):
    if len(s)>64 or not NUM.fullmatch(s):raise ValueError("bounded finite coordinate required")
    return Decimal(s)

def parse(wkt):
    if type(wkt) is not str or len(wkt)>1_000_000:raise ValueError("bounded WKT required")
    m=HEADER.fullmatch(wkt.strip())
    if not m:raise ValueError("POINT or LINESTRING only; nonempty explicit geometry")
    kind,dim,body=m.groups();kind=kind.upper();dim=(dim or '').upper()
    raw=[tuple(x.split()) for x in body.split(',')]
    width=2+len(dim)
    if len(raw)>10000 or kind=="POINT" and len(raw)!=1 or kind=="LINESTRING" and len(raw)<2:
        raise ValueError("invalid vertex count")
    if any(len(x)!=width for x in raw):raise ValueError("explicit coordinate dimensionality required")
    values=[tuple(num(t) for t in x) for x in raw]
    return kind,dim,raw,values

def add_missing_z(wkt,z):
    kind,dim,raw,_=parse(wkt);num(z)
    if dim in ('Z','ZM'):shape=dim;rows=raw
    elif dim=='M':shape='ZM';rows=[(r[0],r[1],z,r[2]) for r in raw]
    else:shape='Z';rows=[(*r,z) for r in raw]
    return f"{kind} {shape} ("+', '.join(' '.join(x) for x in rows)+')'

def review(original,observed,z):
    a=parse(add_missing_z(original,z));b=parse(observed)
    return {"kind_matches":a[0]==b[0],"dimension_matches":a[1]==b[1],
            "vertex_count_matches":len(a[3])==len(b[3]),
            "coordinate_values_match":a[3]==b[3],
            "matches":a[:2]==b[:2] and a[3]==b[3]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('--z',required=True);p.add_argument('--observed',type=Path);a=p.parse_args()
    try:
        for x in [a.original]+([a.observed] if a.observed else []):
            if x.stat().st_size>1_000_000:raise ValueError("WKT file exceeds limit")
        original=a.original.read_text(encoding='utf8')
        if a.observed:
            r=review(original,a.observed.read_text(encoding='utf8'),a.z);print(json.dumps(r));return 0 if r['matches'] else 1
        print(add_missing_z(original,a.z));return 0
    except (ValueError,OSError) as e:p.error(str(e))

if __name__=='__main__':raise SystemExit(main())

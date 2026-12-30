"""Compare approved and captured integer-coordinate glyph outlines and closure."""
import argparse
import hashlib
import json
from pathlib import Path
import re

MAX_BYTES=2_000_000
ARITY={"moveTo":1,"lineTo":1,"curveTo":3,"closePath":0}

def outline(commands):
    if type(commands) is not list or len(commands)>10000:
        raise ValueError("command budget")
    contours=[];current=None
    for item in commands:
        if type(item) is not list or len(item)!=2:raise ValueError("command")
        op,pts=item
        if type(op) is not str or op not in ARITY or type(pts) is not list or len(pts)!=ARITY[op]:
            raise ValueError("unsupported command")
        for p in pts:
            if type(p) is not list or len(p)!=2 or any(type(v) is not int or abs(v)>10**9 for v in p):
                raise ValueError("bounded integer coordinates")
        if op=="moveTo":
            current=[False,[item]]
            contours.append(current)
        elif current is None or current[0]:
            raise ValueError("command outside open contour")
        elif op=="closePath":
            # A close command contributes the return line, unless it is already explicit.
            first=current[1][0][1][0]
            last=current[1][-1][1][-1]
            if last!=first:current[1].append(["lineTo",[first]])
            current[0]=True
        else:
            current[1].append(item)
    return contours

def inventory(value,approved):
    if type(value) is not dict or set(value)!={"sha256","upem","glyphs"}:
        raise ValueError("font record")
    sha=value["sha256"];upem=value["upem"];glyphs=value["glyphs"]
    if type(sha) is not str or re.fullmatch(r"[0-9a-f]{64}",sha) is None or type(upem) is not int or not 16<=upem<=16384:
        raise ValueError("font identity or units")
    if type(glyphs) is not list or not 1<=len(glyphs)<=4096:
        raise ValueError("glyph budget")
    found={}
    for g in glyphs:
        if type(g) is not dict or set(g) not in ({"id","outline"},{"id","error"}):
            raise ValueError("glyph record")
        gid=g["id"]
        if type(gid) is not int or not 0<=gid<=65535 or gid in found:
            raise ValueError("glyph identity")
        if "error" in g:
            if approved or type(g["error"]) is not str or not g["error"]:
                raise ValueError("invalid error record")
            found[gid]=None
        else:
            found[gid]=outline(g["outline"])
            if approved and not all(c[0] for c in found[gid]):
                raise ValueError("approved contour must be closed")
    return found

def review(approved,observed):
    a,b=inventory(approved,True),inventory(observed,False)
    identity=approved["sha256"]==observed["sha256"] and approved["upem"]==observed["upem"]
    missing=a.keys()-b.keys();extra=b.keys()-a.keys()
    geometry=0;exact=0;unavailable=0;closure=0
    for gid in a.keys()&b.keys():
        if b[gid] is None:
            unavailable+=1
            continue
        same=[c[1] for c in a[gid]]==[c[1] for c in b[gid]]
        if same:
            geometry+=1
            if a[gid]==b[gid]:exact+=1
            else:closure+=1
    return {"matched":identity and not missing and not extra and exact==len(a),
            "font_identity_matched":identity,"approved_glyphs":len(a),"observed_glyphs":len(b),
            "missing":len(missing),"extra":len(extra),"unavailable":unavailable,
            "centerline_commands_matched":geometry,"closed_outline_matched":exact,"closure_only_mismatch":closure}

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError("duplicate JSON member")
        out[k]=v
    return out
def read(path):
    with path.open("rb") as f:raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError("file budget")
    return raw
def load(raw):
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path);p.add_argument("observed",type=Path);p.add_argument("--require-approved-sha256",required=True)
    args=p.parse_args()
    try:
        source=read(args.approved)
        if hashlib.sha256(source).hexdigest()!=args.require_approved_sha256:raise ValueError("approved SHA")
        result=review(load(source),load(read(args.observed)))
    except (ValueError,OSError,TypeError,RecursionError):
        p.exit(2,"outline evidence unavailable\n")
    print(json.dumps(result,sort_keys=True))
    return int(not result["matched"])
if __name__=="__main__":raise SystemExit(main())

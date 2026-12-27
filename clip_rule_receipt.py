"""Compare one explicit SVG clip child's directed boundary and clipping rule."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from area_witness import fill_areas
from boundary_equivalence import compare as compare_boundaries
from pathsyntax import parse

SVG="{http://www.w3.org/2000/svg}"
RULES={"nonzero","evenodd"}


def number(value):
    if not isinstance(value,str) or len(value)>64 or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?",value):
        raise ValueError("bounded nonnegative decimal required")
    return Fraction(value)


def read_layout(path):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("ordinary local SVG required")
    with p.open("rb") as f:raw=f.read(1_048_577)
    if len(raw)>1_048_576:raise ValueError("SVG byte budget")
    data=raw.decode("utf8")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)|<\?(?!xml\s)",data,re.I):
        raise ValueError("unsupported document declaration")
    node=ET.fromstring(data)
    if node.tag!=SVG+"svg" or set(node.attrib)!={"width","height","viewBox"} or len(node)!=2:
        raise ValueError("explicit full viewport required")
    for element in node.iter():
        if (element.text and element.text.strip()) or (element.tail and element.tail.strip()):
            raise ValueError("unexpected text")
    w,h=number(node.get("width")),number(node.get("height"))
    if not 0<w<=4096 or not 0<h<=4096:raise ValueError("viewport budget")
    values=node.get("viewBox").split()
    if len(values)!=4 or list(map(number,values))!=[0,0,w,h]:raise ValueError("explicit identity viewport required")
    defs,target=node
    if defs.tag!=SVG+"defs" or defs.attrib or len(defs)!=1:raise ValueError("single local clip definition required")
    cp=defs[0]
    if cp.tag!=SVG+"clipPath" or set(cp.attrib)-{"id","clipPathUnits"} or not 1<=len(cp)<=32:
        raise ValueError("explicit clip children required; inherited parent rules unavailable")
    ident=cp.get("id","")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]{0,63}",ident) or cp.get("clipPathUnits","userSpaceOnUse")!="userSpaceOnUse":
        raise ValueError("explicit local user-space clip required")
    if (target.tag!=SVG+"rect" or len(target) or set(target.attrib)-{"x","y","width","height","fill","clip-path","clip-rule","fill-rule"}
        or target.get("clip-path")!=f"url(#{ident})" or number(target.get("x","0"))!=0 or number(target.get("y","0"))!=0
        or number(target.get("width"))!=w or number(target.get("height"))!=h
        or not re.fullmatch(r"#[0-9a-fA-F]{6}",target.get("fill","")) or
        any(target.get(k,"nonzero") not in RULES for k in ("clip-rule","fill-rule"))):
        raise ValueError("one opaque full-viewport clipped rectangle required")
    return cp,(w,h),target.get("fill").lower(),hashlib.sha256(raw).hexdigest()


def read(path):
    cp,(w,h),fill,sha=read_layout(path)
    if len(cp)!=1:raise ValueError("single clip child required")
    child=cp[0]
    if child.tag!=SVG+"path" or set(child.attrib)-{"d","clip-rule","fill-rule"} or len(child):
        raise ValueError("single linear clip path required")
    if any(child.get(k,"nonzero") not in RULES for k in ("clip-rule","fill-rule")):
        raise ValueError("unsupported child rule")
    d=child.get("d","")
    if len(d)>8192 or any(len(x)>64 for x in re.findall(r"[0-9.]+",d)):raise ValueError("path budget")
    rings=parse(d)
    if sum(map(len,rings))>256 or any(not 0<=x<=w or not 0<=y<=h for ring in rings for x,y in ring):
        raise ValueError("clip geometry outside bounded viewport")
    rule=child.get("clip-rule","nonzero")
    area=fill_areas(rings)[rule]
    return {"rings":rings,"rule":rule,"viewport":(w,h),"fill":fill,"area":area,
            "sha256":sha}


def compare(a,b):
    same_viewport=a["viewport"]==b["viewport"]
    same_fill=a["fill"]==b["fill"]
    same_boundary=compare_boundaries(a["rings"],b["rings"])["same_exact_directed_boundary"]
    same_rule=a["rule"]==b["rule"]
    return {"matches":same_viewport and same_fill and same_boundary and same_rule,
            "same_viewport":same_viewport,"same_opaque_fill":same_fill,"same_directed_clip_boundary":same_boundary,
            "same_explicit_child_clip_rule":same_rule,"approved_clip_rule":a["rule"],"received_clip_rule":b["rule"],
            "approved_continuous_clip_area":str(a["area"]),"received_continuous_clip_area":str(b["area"]),
            "clip_area_delta":str(b["area"]-a["area"]),"approved_sha256":a["sha256"],"received_sha256":b["sha256"]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path);p.add_argument("received",type=Path)
    p.add_argument("--require-approved-sha256")
    a=p.parse_args()
    try:
        old=read(a.approved)
        if a.require_approved_sha256 is not None and a.require_approved_sha256!=old["sha256"]:
            raise ValueError("approved hash mismatch")
        r=compare(old,read(a.received))
    except (OSError,UnicodeError,ValueError,ET.ParseError,RecursionError):
        p.exit(2,"Clip rule evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matches"])


if __name__=="__main__":raise SystemExit(main())

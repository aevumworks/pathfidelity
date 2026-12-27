"""Exact horizontal butt-cap dash projection in an explicit nested SVG viewport."""
import argparse
from fractions import Fraction as Q
import json
from math import isqrt
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from pathsyntax import decimal_token

S="{http://www.w3.org/2000/svg}"
NUMBER=re.compile(r"-?(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,8})?")
LENGTH=re.compile(NUMBER.pattern+r"%?")


def number(value):
    if not isinstance(value,str) or not NUMBER.fullmatch(value):
        raise ValueError("bounded literal number required")
    return Q(value)


def positive(value):
    q=number(value)
    if not 0<q<=4096:raise ValueError("positive bounded geometry required")
    return q


def diagonal(w,h):
    q=(w*w+h*h)/2
    a,b=isqrt(q.numerator),isqrt(q.denominator)
    if a*a!=q.numerator or b*b!=q.denominator:
        raise ValueError("percentage diagonal is not exactly rational")
    return Q(a,b)


def length(value,w,h):
    if not isinstance(value,str) or not LENGTH.fullmatch(value):raise ValueError("unsupported dash length")
    return number(value[:-1])*diagonal(w,h)/100 if value.endswith("%") else number(value)


def only(el,expected,attrs):
    if el.tag!=S+expected or set(el.attrib)!=set(attrs) or (el.text or "").strip() or (el.tail or "").strip():
        raise ValueError("outside explicit SVG subset")


def read(path):
    with Path(path).open("rb") as f:raw=f.read(16385)
    if not raw or len(raw)>16384:raise ValueError("SVG byte budget")
    decoded=raw.decode("utf8")
    if "<!DOCTYPE" in decoded.upper() or "<!ENTITY" in decoded.upper():raise ValueError("unsupported XML declaration")
    root=ET.fromstring(decoded)
    only(root,"svg",("width","height"))
    if len(root)!=1:raise ValueError("single nested viewport required")
    outer=tuple(positive(root.get(k)) for k in ("width","height"))
    view=root[0];only(view,"svg",("width","height"))
    if len(view)!=1:raise ValueError("single path required")
    w,h=(positive(view.get(k)) for k in ("width","height"))
    if w>outer[0] or h>outer[1]:raise ValueError("nested viewport outside root")
    path=view[0];only(path,"path",("d","fill","stroke","stroke-width","stroke-linecap","stroke-dasharray","stroke-dashoffset"))
    if len(path) or path.get("fill")!="none" or path.get("stroke")!="#000" or path.get("stroke-linecap")!="butt":
        raise ValueError("black horizontal butt stroke required")
    m=re.fullmatch(r"M("+NUMBER.pattern+r") ("+NUMBER.pattern+r") H("+NUMBER.pattern+r")",path.get("d",""))
    if not m:raise ValueError("single canonical horizontal path required")
    x,y,end=map(Q,m.groups());sw=positive(path.get("stroke-width"))
    if not 0<=x<end<=w or not 0<=y-sw/2<y+sw/2<=h:
        raise ValueError("path/stroke touches unsupported clipping geometry")
    ds=path.get("stroke-dasharray","").split()
    if len(ds)!=2:raise ValueError("two positive dash/gap lengths required")
    dash,gap=(length(t,w,h) for t in ds)
    offset=length(path.get("stroke-dashoffset"),w,h)
    if not 0<dash<=4096 or not 0<gap<=4096 or abs(offset)>4096:
        raise ValueError("dash budget")
    period=dash+gap
    if int((end-x)/period)+3>4096:raise ValueError("interval budget")
    # SVG positive dashoffset advances the pattern at the path start.
    phase=offset%period
    pos=x-phase
    spans=[]
    while pos<end:
        lo=max(x,pos);hi=min(end,pos+dash)
        if lo<hi:spans.append((lo,hi))
        pos+=period
    return {"geometry":(outer,x,y,end,sw),"view":(w,h),"dash":dash,"gap":gap,"offset":offset,"spans":spans}


def difference_intervals(a,b):
    if a["geometry"]!=b["geometry"]:raise ValueError("only unchanged root canvas/path/stroke geometry supported")
    events={}
    for k,r in enumerate((a,b)):
        for lo,hi in r["spans"]:
            events.setdefault(lo,[0,0])[k]+=1;events.setdefault(hi,[0,0])[k]-=1
    active=[0,0];prior=None
    kinds={(1,0):"removed",(0,1):"added",(1,1):"common"}
    for coordinate,delta in sorted(events.items()):
        kind=kinds.get(tuple(active))
        if prior is not None and kind is not None:
            yield prior,coordinate,kind
        active=[x+y for x,y in zip(active,delta)];prior=coordinate


def report(a,b):
    def summary(r):
        spans=r["spans"]
        return {"viewport":[str(x) for x in r["view"]],"dash":str(r["dash"]),"gap":str(r["gap"]),
                "offset":str(r["offset"]),"intervals":len(spans),"painted_length":str(sum((hi-lo for lo,hi in spans),Q(0)))}
    lengths={kind:Q(0) for kind in ("common","removed","added")}
    for lo,hi,kind in difference_intervals(a,b):
        lengths[kind]+=hi-lo
    lost,added=lengths["removed"],lengths["added"]
    return {"scope":"unchanged_horizontal_butt_stroke_exact_dash_intervals","matches":lost==added==0,
            "reference":summary(a),"delivery":summary(b),"removed_length":str(lost),"added_length":str(added)}


def compare(approved,received):
    return report(read(approved),read(received))


def render_diff(a,b,result):
    """Standalone exact geometry, not embedded source SVG or raster proof."""
    (w,h),_,y,_,sw=a["geometry"]
    width,height,top,bottom=map(decimal_token,(w,h,y-sw/2,y+sw/2))
    paths={kind:[] for kind in ("common","removed","added")}
    for lo,hi,kind in difference_intervals(a,b):
        x0,x1=map(decimal_token,(lo,hi))
        paths[kind].append(f"M{x0} {top}H{x1}V{bottom}H{x0}Z")
    colors={"common":"#0f766e","removed":"#dc2626","added":"#2563eb"}
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
           '<title>Exact horizontal dash coverage difference</title>',
           f'<desc>Teal: common. Red: removed {result["removed_length"]} units. Blue: added {result["added_length"]} units. Geometry only.</desc>']
    for kind,color in colors.items():
        if paths[kind]:
            parts.append(f'<path id="{kind}" fill="{color}" fill-rule="nonzero" d="{" ".join(paths[kind])}"/>')
    parts.append("</svg>")
    return ("\n".join(parts)+"\n").encode("utf8")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path);p.add_argument("received",type=Path)
    p.add_argument("--diff-svg",type=Path,help="new standalone geometry difference SVG; never overwrites")
    a=p.parse_args()
    try:
        old,new=read(a.approved),read(a.received)
        r=report(old,new)
        if a.diff_svg is not None:
            if a.diff_svg.suffix.lower()!=".svg":raise ValueError("new SVG output required")
            overlay=render_diff(old,new,r)
            with a.diff_svg.open("xb") as f:f.write(overlay)
    except (OSError,ValueError,TypeError,ET.ParseError,ZeroDivisionError):
        p.exit(2,"viewport dash evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matches"])

if __name__=="__main__":raise SystemExit(main())

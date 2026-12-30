"""Compare the exact coverage of bounded axis-aligned rectangular SVG clip children."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from clip_rule_receipt import SVG,RULES,number,read_layout
from pathsyntax import parse,decimal_token


def rectangle_ring(ring):
    if len(ring)!=4:raise ValueError("only four-corner rectangular rings")
    xs=sorted({p[0] for p in ring});ys=sorted({p[1] for p in ring})
    if len(xs)!=2 or len(ys)!=2 or set(ring)!={(x,y) for x in xs for y in ys}:
        raise ValueError("axis-aligned rectangle required")
    edges=list(zip(ring,ring[1:]+ring[:1]))
    if any((a[0]==b[0])==(a[1]==b[1]) for a,b in edges):raise ValueError("rectangle edge order")
    cross=sum(a[0]*b[1]-b[0]*a[1] for a,b in edges)
    if not cross:raise ValueError("degenerate rectangle")
    return (xs[0],ys[0],xs[1],ys[1],1 if cross>0 else -1)


def read(path):
    cp,(w,h),fill,sha=read_layout(path)
    children=[];count=0
    for node in cp:
        if len(node) or any(node.get(k,"nonzero") not in RULES for k in ("clip-rule","fill-rule")):
            raise ValueError("explicit leaf clip child required")
        rule=node.get("clip-rule","nonzero")
        if node.tag==SVG+"rect" and not set(node.attrib)-{"x","y","width","height","clip-rule","fill-rule"}:
            x,y=number(node.get("x","0")),number(node.get("y","0"))
            rw,rh=number(node.get("width")),number(node.get("height"))
            if not rw or not rh:raise ValueError("positive rectangle extent required")
            rects=[(x,y,x+rw,y+rh,1)]
        elif node.tag==SVG+"path" and not set(node.attrib)-{"d","clip-rule","fill-rule"}:
            d=node.get("d","")
            if len(d)>8192 or any(len(x)>64 for x in re.findall(r"[0-9.]+",d)):
                raise ValueError("path budget")
            rects=[rectangle_ring(r) for r in parse(d)]
        else:raise ValueError("only explicit rects and rectangular linear paths")
        count+=len(rects)
        if count>32 or any(not (0<=x0<x1<=w and 0<=y0<y1<=h) for x0,y0,x1,y1,_ in rects):
            raise ValueError("rectangle inventory or viewport bounds")
        children.append((rule,rects))
    return {"children":children,"viewport":(w,h),"fill":fill,"sha256":sha}


def covered(children,x,y):
    for rule,rects in children:
        signs=[sign for x0,y0,x1,y1,sign in rects if x0<x<x1 and y0<y<y1]
        if (len(signs)%2 if rule=="evenodd" else sum(signs)!=0):
            return True
    return False


def _coverage_rows(children,xs,ys):
    """One exact bitset per x interval; union only after resolving each child."""
    nx,ny=max(0,len(xs)-1),max(0,len(ys)-1)
    xi={v:i for i,v in enumerate(xs)}
    yi={v:i for i,v in enumerate(ys)}
    union=[0]*nx
    for rule,rects in children:
        if not rects:continue
        rows={}
        indexed=[(xi[x0],xi[x1],yi[y0],yi[y1],sign)
                 for x0,y0,x1,y1,sign in rects]
        if rule=="evenodd" or all(r[-1]>0 for r in indexed) or all(r[-1]<0 for r in indexed):
            for x0,x1,y0,y1,_ in indexed:
                mask=((1<<(y1-y0))-1)<<y0
                for x in range(x0,x1):
                    rows[x]=(rows.get(x,0)^mask if rule=="evenodd" else rows.get(x,0)|mask)
        else:
            # Opposite winding inside a single child can cancel. Accumulate
            # signed boundary events, then evaluate the winding on each cell.
            events={}
            for x0,x1,y0,y1,sign in indexed:
                for x in range(x0,x1):
                    if x not in events:events[x]=[0]*(ny+1)
                    events[x][y0]+=sign
                    events[x][y1]-=sign
            for x,delta in events.items():
                winding=mask=0
                for y in range(ny):
                    winding+=delta[y]
                    if winding:mask|=1<<y
                rows[x]=mask
        for x,mask in rows.items():union[x]|=mask
    return union


def coverage_cells(a,b):
    all_rects=[rect for doc in (a,b) for _,rects in doc["children"] for rect in rects]
    xs=sorted({x for row in all_rects for x in (row[0],row[2])})
    ys=sorted({y for row in all_rects for y in (row[1],row[3])})
    left_rows=_coverage_rows(a["children"],xs,ys)
    right_rows=_coverage_rows(b["children"],xs,ys)
    for i,(x0,x1) in enumerate(zip(xs,xs[1:])):
        left,right=left_rows[i],right_rows[i]
        remaining=left|right
        # Lowest bit first preserves historical y ordering in the overlay.
        while remaining:
            bit=remaining&-remaining
            j=bit.bit_length()-1
            yield x0,ys[j],x1,ys[j+1],bool(left&bit),bool(right&bit)
            remaining^=bit


def compare(a,b):
    area_a=area_b=removed=added=Fraction(0)
    for x0,y0,x1,y1,left,right in coverage_cells(a,b):
        size=(x1-x0)*(y1-y0)
        if left:area_a+=size
        if right:area_b+=size
        if left and not right:removed+=size
        if right and not left:added+=size
    viewport=a["viewport"]==b["viewport"];fill=a["fill"]==b["fill"]
    return {"matches":viewport and fill and not(removed or added),
            "same_viewport":viewport,"same_opaque_fill":fill,
            "same_continuous_clip_coverage":not(removed or added),
            "approved_area":str(area_a),"received_area":str(area_b),
            "removed_area":str(removed),"added_area":str(added),
            "approved_sha256":a["sha256"],"received_sha256":b["sha256"]}


def render_diff(a,b,result):
    """Safe standalone geometry overlay, not a rendering of the source SVG."""
    width=decimal_token(max(a["viewport"][0],b["viewport"][0]))
    height=decimal_token(max(a["viewport"][1],b["viewport"][1]))
    paths={"common":[],"removed":[],"added":[]}
    for x0,y0,x1,y1,left,right in coverage_cells(a,b):
        kind="common" if left and right else "removed" if left else "added"
        x0,y0,x1,y1=map(decimal_token,(x0,y0,x1,y1))
        # Identically wound, disjoint rectangular cells combine with
        # nonzero fill; no source XML/style/script is embedded.
        paths[kind].append(f"M{x0} {y0}H{x1}V{y1}H{x0}Z")
    colors={"common":"#0f766e","removed":"#dc2626","added":"#2563eb"}
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
           '<title>Exact clipped-region difference</title>',
           f'<desc>Teal: common. Red: removed {result["removed_area"]} square units. Blue: added {result["added_area"]} square units. Geometry only.</desc>']
    for kind in ("common","removed","added"):
        if paths[kind]:
            parts.append(f'<path id="{kind}" fill="{colors[kind]}" fill-rule="nonzero" d="{" ".join(paths[kind])}"/>')
    parts.append("</svg>")
    return ("\n".join(parts)+"\n").encode("utf8")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path);p.add_argument("received",type=Path)
    p.add_argument("--require-approved-sha256")
    p.add_argument("--diff-svg",type=Path,help="new standalone geometry difference SVG; never overwrites")
    a=p.parse_args()
    try:
        old=read(a.approved)
        if a.require_approved_sha256 is not None and a.require_approved_sha256!=old["sha256"]:
            raise ValueError("approved hash mismatch")
        received=read(a.received)
        r=compare(old,received)
        if a.diff_svg is not None:
            if a.diff_svg.suffix.lower()!=".svg":raise ValueError("new SVG output required")
            overlay=render_diff(old,received,r)
            with a.diff_svg.open("xb") as f:f.write(overlay)
    except (OSError,ValueError,UnicodeError,ET.ParseError,RecursionError):
        p.exit(2,"Clip union evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matches"])


if __name__=="__main__":raise SystemExit(main())

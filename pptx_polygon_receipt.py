"""Verify an explicitly named unrotated slide freeform's ordered straight vertices."""
import argparse, hashlib, json, re
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile,BadZipFile
import xml.etree.ElementTree as ET

NS={"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
    "a":"http://schemas.openxmlformats.org/drawingml/2006/main"}

def tag(prefix,name):return "{"+NS[prefix]+"}"+name

def unique_pairs(items):
    obj={}
    for k,v in items:
        if k in obj:raise ValueError("duplicate key")
        obj[k]=v
    return obj

def plan_vertices(plan):
    if type(plan) is not dict or set(plan)!={"slide","name","vertices_emu"}:
        raise ValueError("explicit slide, shape, and absolute vertices")
    slide,name,points=(plan[k] for k in ("slide","name","vertices_emu"))
    if type(slide) is not int or not 1<=slide<=10000 or type(name) is not str or not 1<=len(name)<=256 or type(points) is not list or not 3<=len(points)<=10000:
        raise ValueError("bounded plan")
    if any(type(p) is not list or len(p)!=2 or any(type(n) is not int or not -100_000_000<=n<=100_000_000 for n in p) for p in points):
        raise ValueError("exact bounded EMU coordinates")
    return points

def only(element,path):
    rows=element.findall(path,NS)
    if len(rows)!=1:raise ValueError("expected one "+path)
    return rows[0]

def number(element,key):
    value=element.get(key,"")
    if not re.fullmatch(r"-?[0-9]{1,12}",value):raise ValueError("numeric coordinate")
    return int(value)

def actual(path,plan):
    plan_vertices(plan)
    member=f"ppt/slides/slide{plan['slide']}.xml"
    with ZipFile(path) as z:
        matches=[i for i in z.infolist() if i.filename==member]
        if len(matches)!=1 or matches[0].file_size>4*1024*1024:raise ValueError("slide unavailable")
        raw=z.read(matches[0])
    raw=raw.decode("utf-8-sig")
    if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper():raise ValueError("unsupported XML")
    root=ET.fromstring(raw)
    tree=only(root,"p:cSld/p:spTree")
    shapes=[s for s in tree.findall("p:sp",NS) if only(s,"p:nvSpPr/p:cNvPr").get("name")==plan["name"]]
    if len(shapes)!=1:raise ValueError("unique top-level freeform required")
    shape=shapes[0]
    xfrm=only(shape,"p:spPr/a:xfrm")
    if xfrm.get("rot","0")!="0" or xfrm.get("flipH","0") not in ("0","false") or xfrm.get("flipV","0") not in ("0","false"):
        raise ValueError("rotated or flipped freeform outside profile")
    off,ext=only(xfrm,"a:off"),only(xfrm,"a:ext")
    x,y,w,h=number(off,"x"),number(off,"y"),number(ext,"cx"),number(ext,"cy")
    contour=only(shape,"p:spPr/a:custGeom/a:pathLst/a:path")
    pw,ph=number(contour,"w"),number(contour,"h")
    if min(w,h,pw,ph)<=0:raise ValueError("nondegenerate positive extent required")
    ops=list(contour)
    if not 4<=len(ops)<=10001 or ops[0].tag!=tag("a","moveTo") or ops[-1].tag!=tag("a","close") or len(ops[-1]) or any(op.tag!=tag("a","lnTo") for op in ops[1:-1]):
        raise ValueError("single closed straight polygon required")
    points=[]
    for op in ops[:-1]:
        q=only(op,"a:pt")
        if len(op)!=1:raise ValueError("one point per operation")
        points.append([x+Fraction(number(q,"x")*w,pw),y+Fraction(number(q,"y")*h,ph)])
    return points

def review(path,plan):
    want=plan_vertices(plan); got=actual(path,plan)
    # rational strings preserve fractional reconstructed coordinates exactly
    return {"matched":got==want,"expected_emu":want,"actual_emu":[[str(x),str(y)] for x,y in got]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path);p.add_argument("pptx",type=Path);p.add_argument("--plan-sha256",required=True);a=p.parse_args()
    try:
        if a.plan.stat().st_size>4*1024*1024:raise ValueError("plan size")
        raw=a.plan.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:raise ValueError("plan pin")
        result=review(a.pptx,json.loads(raw,object_pairs_hook=unique_pairs))
    except (ValueError,OSError,TypeError,ET.ParseError,BadZipFile,RuntimeError,RecursionError,OverflowError):
        print('{"status":"unavailable"}');return 2
    print(json.dumps(result,sort_keys=True));return int(not result["matched"])

if __name__=="__main__":raise SystemExit(main())

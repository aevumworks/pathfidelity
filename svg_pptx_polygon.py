"""Convert a deliberately narrow SVG polygon layer into editable PPTX shapes."""
import argparse, hashlib, io, json, re
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile,BadZipFile
import xml.etree.ElementTree as ET
from pptx_polygon_receipt import review,only,NS,tag,number

SVG="{http://www.w3.org/2000/svg}"
WIDTH,HEIGHT=12_192_000,6_858_000  # 13 1/3 x 7.5 inch, exact 16:9
NUM=r"[+-]?(?:[0-9]{1,9}(?:\.[0-9]{1,9})?|\.[0-9]{1,9})"
SEP=r"(?:\s*,\s*|\s+)"
LIST=re.compile(NUM+r"(?:"+SEP+NUM+r")*")

def numbers(text):
    if type(text) is not str or not LIST.fullmatch(text.strip()):
        raise ValueError("explicit decimal coordinate list")
    return [Fraction(s) for s in re.split(r"[\s,]+",text.strip())]

def xml(raw):
    if len(raw)>2*1024*1024:raise ValueError("bounded XML size")
    text=raw.decode("utf-8-sig")
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():raise ValueError("unsupported XML")
    return ET.fromstring(text)

def integer(value):
    if value.denominator!=1:raise ValueError("nonintegral EMU; choose exact source grid")
    return value.numerator

def source_plan(raw):
    root=xml(raw)
    if root.tag!=SVG+"svg" or set(root.attrib)!={"viewBox"} or (root.text or "").strip():
        raise ValueError("root SVG with only viewBox")
    box=numbers(root.get("viewBox"))
    if len(box)!=4 or box[2]<=0 or box[3]<=0:raise ValueError("positive viewBox")
    x0,y0,w,h=box
    scale=min(Fraction(WIDTH)/w,Fraction(HEIGHT)/h)
    ox=(WIDTH-w*scale)/2;oy=(HEIGHT-h*scale)/2
    rows=[];seen=set()
    for el in root:
        if el.tag!=SVG+"polygon" or set(el.attrib)!={"id","points","fill","stroke"} or el.get("stroke")!="none" or len(el) or (el.text or "").strip() or (el.tail or "").strip():
            raise ValueError("only direct solid polygons with explicit stroke=none")
        ident=el.get("id");color=el.get("fill")
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]{0,127}",ident) or ident in seen or not re.fullmatch(r"#[0-9A-Fa-f]{6}",color):
            raise ValueError("unique ASCII name, exact RGB color")
        seen.add(ident)
        pts=numbers(el.get("points"))
        if not 6<=len(pts)<=20000 or len(pts)%2:raise ValueError("bounded coordinate pairs")
        vertices=[]
        for x,y in zip(pts[::2],pts[1::2]):
            if not x0<=x<=x0+w or not y0<=y<=y0+h:raise ValueError("point outside viewBox")
            vertices.append([integer(ox+(x-x0)*scale),integer(oy+(y-y0)*scale)])
        if len({x for x,y in vertices})<2 or len({y for x,y in vertices})<2:raise ValueError("degenerate extent")
        rows.append({"shape":{"slide":1,"name":ident,"vertices_emu":vertices},"rgb":color[1:].upper()})
    if not 1<=len(rows)<=256:raise ValueError("bounded polygon roster")
    return rows

def verify(file,rows):
    # Reader is independent of python-pptx and verifies native freeform shape order
    # and the exact stored fill/no-stroke declarations.
    with ZipFile(file) as z:
        def member(name):
            metas=[i for i in z.infolist() if i.filename==name]
            if len(metas)!=1 or metas[0].file_size>2*1024*1024:raise ValueError("member unavailable")
            return xml(z.read(metas[0]))
        presentation=member("ppt/presentation.xml")
        size=only(presentation,"p:sldSz")
        if (number(size,"cx"),number(size,"cy"))!=(WIDTH,HEIGHT):raise ValueError("wrong canvas")
        roster=only(presentation,"p:sldIdLst")
        if len(roster)!=1:raise ValueError("one slide required")
        slide=only(roster,"p:sldId")
        rid=slide.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        rels=member("ppt/_rels/presentation.xml.rels")
        found=[r for r in rels if r.get("Id")==rid]
        if len(found)!=1 or found[0].get("Type")!="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" or found[0].get("Target")!="slides/slide1.xml" or found[0].get("TargetMode","Internal")!="Internal":
            raise ValueError("explicit single slide member binding required")
        tree=only(member("ppt/slides/slide1.xml"),"p:cSld/p:spTree")
        shapes=[s for s in tree if s.tag not in (tag("p","nvGrpSpPr"),tag("p","grpSpPr"))]
        if any(s.tag!=tag("p","sp") for s in shapes):raise ValueError("unexpected object")
        names=[only(s,"p:nvSpPr/p:cNvPr").get("name") for s in shapes]
        if names!=[r["shape"]["name"] for r in rows]:
            return {"matched":False,"reason":"shape order or roster","actual_names":names}
        color_line=[]
        for shape,row in zip(shapes,rows):
            props=only(shape,"p:spPr")
            solid=only(props,"a:solidFill")
            rgb=only(solid,"a:srgbClr")
            line=only(props,"a:ln")
            color_line.append(len(solid)==1 and len(rgb)==0 and rgb.get("val")==row["rgb"] and len(line)==1 and len(line.findall("a:noFill",NS))==1)
    results=[]
    for row,appearance in zip(rows,color_line):
        geom=review(file,row["shape"])
        results.append({"name":row["shape"]["name"],"geometry":geom,"explicit_fill_no_stroke":appearance})
    return {"matched":all(r["geometry"]["matched"] and r["explicit_fill_no_stroke"] for r in results),"shapes":results}

def create(rows):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx_polygon_native import add_exact
    prs=Presentation();prs.slide_width=WIDTH;prs.slide_height=HEIGHT
    prs.core_properties.author="Dot (AI-assisted demo)";prs.core_properties.last_modified_by="Dot"
    prs.core_properties.title="Editable polygon layer"
    slide=prs.slides.add_slide(prs.slide_layouts[6])
    for row in rows:
        shape=add_exact(slide,row["shape"])
        shape.fill.solid();shape.fill.fore_color.rgb=RGBColor.from_string(row["rgb"])
        shape.line.fill.background()
    buf=io.BytesIO();prs.save(buf)
    return buf.getvalue()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg",type=Path);p.add_argument("pptx",type=Path)
    p.add_argument("--svg-sha256",required=True);p.add_argument("--create",action="store_true");a=p.parse_args()
    try:
        if a.svg.stat().st_size>2*1024*1024:raise ValueError("source size")
        raw=a.svg.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.svg_sha256:raise ValueError("source pin")
        rows=source_plan(raw)
        if a.create:
            payload=create(rows)
            if not verify(io.BytesIO(payload),rows)["matched"]:raise ValueError("candidate mismatch")
            with a.pptx.open("xb") as f:f.write(payload)
        result=verify(a.pptx,rows)
    except (OSError,ValueError,TypeError,ET.ParseError,BadZipFile,RuntimeError,RecursionError,OverflowError):
        print('{"status":"unavailable"}');return 2
    print(json.dumps(result,sort_keys=True));return int(not result["matched"])

if __name__=="__main__":raise SystemExit(main())

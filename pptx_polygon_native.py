"""Actual Python-pptx files: documented local coordinates versus relative/fractional misuse."""
import argparse,hashlib,io,json,tempfile
from pathlib import Path
from pptx import Presentation,__version__
from pptx.util import Inches
from pptx_polygon_receipt import review,plan_vertices,unique_pairs

def add_exact(slide,plan):
    points=plan_vertices(plan)
    # A single common coordinate system: one local unit is one EMU.
    if len({x for x,y in points})<2 or len({y for x,y in points})<2:raise ValueError("degenerate")
    b=slide.shapes.build_freeform(*points[0],scale=1)
    b.add_line_segments(points[1:],close=True)
    s=b.convert_to_shape();s.name=plan["name"]
    return s

SHAPES=[[(2,2.5),(4.5,2.5),(4,5.5),(2.5,5.5)],
        [(1.25,2.75),(3.75,2.25),(2.5,4.5)],
        [(3,1),(1,2),(2,4),(4,3)],[(0.5,0.75),(3,1),(2.75,3),(0.5,2.25)]]

def run(directory):
    records=[]
    for i,points in enumerate(SHAPES):
        plan={"slide":1,"name":"Delivery polygon","vertices_emu":[[int(Inches(x)),int(Inches(y))] for x,y in points]}
        for mode in ("mixed_relative_inches","absolute_inches","exact_emu"):
            p=Presentation();p.slide_width=Inches(13.333);p.slide_height=Inches(7.5)
            s=p.slides.add_slide(p.slide_layouts[6])
            x,y=points[0]
            if mode=="exact_emu":add_exact(s,plan)
            else:
                b=s.shapes.build_freeform(x,y,scale=Inches(1))
                b.add_line_segments(points[1:] if mode=="absolute_inches" else [(a-x,c-y) for a,c in points[1:]],close=True)
                shape=b.convert_to_shape();shape.name=plan["name"]
            file=directory/f"{i}-{mode}.pptx";p.save(file)
            records.append({"shape":i,"mode":mode,"receipt":review(file,plan)})
    return {"python_pptx":__version__,"records":records}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",type=Path);p.add_argument("--output",type=Path)
    p.add_argument("--plan-sha256");a=p.parse_args()
    if not any((a.plan,a.output,a.plan_sha256)):
        with tempfile.TemporaryDirectory() as d:
            print(json.dumps(run(Path(d)),sort_keys=True,separators=(",",":")))
        return 0
    if not all((a.plan,a.output,a.plan_sha256)):
        p.error("all three writer options required")
    try:
        if a.plan.stat().st_size>4*1024*1024:raise ValueError("plan size")
        raw=a.plan.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:raise ValueError("plan pin")
        plan=json.loads(raw,object_pairs_hook=unique_pairs);points=plan_vertices(plan)
        if plan["slide"]!=1:raise ValueError("new single-slide presentation only")
        prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
        if any(not (0<=x<=prs.slide_width and 0<=y<=prs.slide_height) for x,y in points):
            raise ValueError("outside new slide")
        add_exact(prs.slides.add_slide(prs.slide_layouts[6]),plan)
        buf=io.BytesIO();prs.save(buf);buf.seek(0)
        if not review(buf,plan)["matched"]:raise ValueError("independent receipt did not pass")
        with a.output.open("xb") as f:f.write(buf.getvalue())
        result=review(a.output,plan)
    except (OSError,ValueError,TypeError,RecursionError,OverflowError):
        print('{"status":"unavailable"}');return 2
    print(json.dumps(result,sort_keys=True));return int(not result["matched"])

if __name__=="__main__":raise SystemExit(main())

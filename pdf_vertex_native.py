"""Actual native PDF writes and readback on invented coordinate rosters."""
import json
import hashlib
import subprocess
import sys
from pathlib import Path
import tempfile
from pypdf import PdfWriter
from pypdf.annotations import Polygon, PolyLine
from pypdf.generic import ArrayObject, FloatObject, NameObject, TextStringObject
from pdf_vertex_receipt import read_pdf, review


def replay():
    output=[]
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        for kind, cls in [("/Polygon",Polygon),("/PolyLine",PolyLine)]:
            for j,shift in enumerate((0,0.25,0.5,0.75)):
                points=[(12.25+shift,22.5),(43.75,56.25+shift),(67.5,34.75)]
                wanted=[str(x) for p in points for x in p]
                plan=[{"page":0,"id":"mark","kind":kind,"vertices":wanted,
                       "rect":[str(min(p[0] for p in points)),str(min(p[1] for p in points)),
                               str(max(p[0] for p in points)),str(max(p[1] for p in points))]}]
                for fixed in (False,True):
                    w=PdfWriter();w.add_blank_page(100,100)
                    ann=cls(points)
                    ann[NameObject("/NM")]=TextStringObject("mark")
                    if fixed:
                        ann[NameObject("/Vertices")]=ArrayObject([FloatObject(x) for x in wanted])
                    w.add_annotation(0,ann)
                    dest=root/f"{kind[1:]}-{j}-{fixed}.pdf"
                    with dest.open("wb") as f:w.write(f)
                    r=review(plan,read_pdf(dest))
                    approved=root/"plan.json"
                    approved.write_text(json.dumps({"annotations":plan}),encoding="utf-8")
                    pin=hashlib.sha256(approved.read_bytes()).hexdigest()
                    proc=subprocess.run([sys.executable,"-B","pdf_vertex_receipt.py",str(approved),pin,str(dest)],
                                        capture_output=True,text=True)
                    if proc.returncode!=int(not r["matched"]) or json.loads(proc.stdout)!=r:
                        raise ValueError("CLI receipt disagreement")
                    output.append({"kind":kind,"case":j,"explicit_float":fixed,
                                   "matched":r["matched"],"issues":[e["issue"] for e in r["issues"]]})
    return output


if __name__=="__main__":print(json.dumps(replay(),sort_keys=True))

"""Replay generated actual PPTX variants and verify independent ZIP declarations."""
import io,json
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from pptx import __version__
from svg_pptx_polygon import source_plan,create,verify,NS,only

def modified(raw,kind):
    out=io.BytesIO()
    with ZipFile(io.BytesIO(raw)) as src,ZipFile(out,"w") as dst:
        for m in src.infolist():
            data=src.read(m)
            if m.filename=="ppt/slides/slide1.xml":
                root=ET.fromstring(data);tree=only(root,"p:cSld/p:spTree")
                shapes=tree.findall("p:sp",NS)
                if kind=="color":only(shapes[1],"p:spPr/a:solidFill/a:srgbClr").set("val","FFFFFF")
                elif kind=="vertex":
                    pt=only(shapes[1],"p:spPr/a:custGeom/a:pathLst/a:path/a:moveTo/a:pt")
                    pt.set("x",str(int(pt.get("x"))+1))
                elif kind=="order":tree.remove(shapes[0]);tree.append(shapes[0])
                elif kind=="missing":tree.remove(shapes[0])
                data=ET.tostring(root,encoding="utf-8")
            dst.writestr(m,data)
    return out.getvalue()

def run():
    raw=(Path(__file__).resolve().parent/"svg-pptx-demo/mountain.svg").read_bytes()
    square=b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><polygon id="A" points="0,0 100,0 50.5,100" fill="#123abc" stroke="none"/><polygon id="B" points="10,5 20,5 30,10" fill="#334455" stroke="none"/></svg>'
    result=[]
    for name,source in (("mountain",raw),("square",square)):
        rows=source_plan(source);pptx=create(rows)
        for kind in ("valid","color","vertex","order","missing"):
            candidate=pptx if kind=="valid" else modified(pptx,kind)
            receipt=verify(io.BytesIO(candidate),rows)
            result.append([name,kind,receipt["matched"],len(rows)])
            assert receipt["matched"]==(kind=="valid")
    return {"python_pptx":__version__,"controls":result}

if __name__=="__main__":print(json.dumps(run(),sort_keys=True,separators=(",",":")))

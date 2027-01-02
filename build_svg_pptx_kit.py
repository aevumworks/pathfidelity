"""Build deterministic read-only SVG/PPTX trial ZIP from pinned example bytes."""
import argparse,hashlib,io
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_STORED
SVG_PIN="83f4ee81487033cdb5c659274355cf47f307c48a586cddbe78beec307b374ec4"
PPTX_PIN="28dfffcc6db2b9d53f9c3876174f116b510d384cedd112c34f0af52c789b80b8"
ENTRY=b'''import argparse,hashlib,json
from pathlib import Path
from zipfile import BadZipFile
from xml.etree.ElementTree import ParseError
from svg_pptx_polygon import source_plan,verify

def main():
    p=argparse.ArgumentParser(description="Read-only SVG polygon/PPTX receipt",allow_abbrev=False)
    p.add_argument("svg",type=Path)
    p.add_argument("pptx",type=Path)
    p.add_argument("--svg-sha256",required=True)
    a=p.parse_args()
    try:
        if a.svg.stat().st_size>2*1024*1024:raise ValueError("size")
        raw=a.svg.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=a.svg_sha256:raise ValueError("pin")
        result=verify(a.pptx,source_plan(raw))
    except (OSError,ValueError,TypeError,ParseError,BadZipFile,RuntimeError,RecursionError,OverflowError):
        print('{"status":"unavailable"}');return 2
    print(json.dumps(result,sort_keys=True));return int(not result["matched"])

if __name__=="__main__":raise SystemExit(main())
'''

def archive(entries):
    buf=io.BytesIO()
    with ZipFile(buf,"w",compression=ZIP_STORED) as z:
        for name,data in sorted(entries.items()):
            info=ZipInfo(name,(2027,1,1,0,0,0))
            info.create_system=3;info.external_attr=0o100644<<16
            z.writestr(info,data)
    return buf.getvalue()

def checked(path,pin):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError("fixed demo drift")
    return raw

def build(root):
    source=checked(root/"svg-pptx-demo/mountain.svg",SVG_PIN)
    pptx=checked(root/"svg-pptx-demo/mountain.pptx",PPTX_PIN)
    wrong=source.replace(b"#F8CE86",b"#FF0000")
    assert wrong!=source
    wrongpin=hashlib.sha256(wrong).hexdigest()
    app=archive({"__main__.py":ENTRY,"svg_pptx_polygon.py":(root/"svg_pptx_polygon.py").read_bytes(),
                 "pptx_polygon_receipt.py":(root/"pptx_polygon_receipt.py").read_bytes()})
    instructions=f"""Editable polygon PowerPoint / read-only trial (Python 3.10+)
Extract this ZIP into a new directory. Open mountain.pptx in your
presentation editor: five native editable shapes, not an image.
No PowerPoint, API, network or package installation is required to
run the independent receipt. From the extracted folder:

python -S -B verify.pyz mountain.svg mountain.pptx --svg-sha256 {SVG_PIN}
Expected exit 0: same geometry, order, declared color/no-stroke.

python -S -B verify.pyz different-color.svg mountain.pptx --svg-sha256 {wrongpin}
Expected exit 1: deliberately different approved moon color.

Use the second command with the first command's pin: exit 2.
Source and delivered file remain unchanged.
Original PPTX SHA-256: {PPTX_PIN}
The source profile is direct named solid polygons only; unsupported
SVG features are rejected. No pixel equivalence or Office UI claim.
The read-only kit does not create or edit a presentation.
"""
    return archive({"TRY.txt":instructions.encode(),"mountain.svg":source,"mountain.pptx":pptx,
                    "different-color.svg":wrong,"verify.pyz":app,"LICENSE":(root/"LICENSE").read_bytes()})

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("output",type=Path);a=p.parse_args()
    with a.output.open("xb") as f:f.write(build(Path(__file__).resolve().parent))

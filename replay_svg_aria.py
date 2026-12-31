"""Run whole SVGO then independently compare static ARIA declarations and pixels."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from svg_aria_reference_receipt import review


def replay(module):
    from PIL import Image
    here=Path(__file__).resolve().parent
    version=subprocess.check_output(["inkscape","--version"],text=True).splitlines()[0]
    if not version.startswith("Inkscape "):raise ValueError("Inkscape required")
    rows=[]
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        subprocess.run(["node",str(here/"capture_svg_aria.cjs"),str(Path(module).resolve()),d],check=True,timeout=30)
        for name in ("fixture","default","preserve","no-cleanup","preserve-both"):
            source=root/(name+".svg")
            target=root/(name+".png")
            subprocess.run(["inkscape",str(source),"--export-type=png","--export-filename="+str(target)],check=True,timeout=30,capture_output=True)
            im=Image.open(target).convert("RGBA")
            rows.append({"name":name,"size":list(im.size),"rgba_sha256":hashlib.sha256(im.tobytes()).hexdigest(),
                         "receipt":review(source.read_bytes(),"img",["Delivery","Receipt"],["Two checks"])})
    return {"svgo":"4.1.0","inkscape":version.split()[1],"browser_ax_observed":False,"rows":rows}


if __name__=="__main__":
    print(json.dumps(replay(sys.argv[1]),sort_keys=True,indent=2))

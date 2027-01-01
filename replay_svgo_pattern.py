"""Render only bundled original/optimized SVG fixtures in an installed Inkscape."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from PIL import Image

ROOT=Path(__file__).resolve().parent


def replay():
    fixtures=json.loads((ROOT/"svgo-pattern-captured.json").read_text())
    results=[]
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        env=os.environ.copy();env["XDG_CONFIG_HOME"]=str(root/"config")
        for row in fixtures:
            images={}
            for mode in ("source","remove","default"):
                svg=root/f"{mode}.svg";png=root/f"{mode}.png"
                svg.write_text(row[mode],encoding="utf-8")
                if png.exists():png.unlink()
                subprocess.run(["inkscape",str(svg),"--export-type=png",f"--export-filename={png}"],
                               env=env,check=True,capture_output=True,timeout=15)
                with Image.open(png) as img:
                    assert img.size==(100,20)
                    images[mode]=img.convert("RGBA").tobytes()
            def count(color,data):return sum(data[i:i+4]==bytes(color) for i in range(0,len(data),4))
            report={"id":row["id"],"source_red":count((255,0,0,255),images["source"]),
                    "source_white":count((255,255,255,255),images["source"])}
            for mode in ("remove","default"):
                a,b=images["source"],images[mode]
                report[mode+"_changed"]=sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4))
                report[mode+"_red"]=count((255,0,0,255),b)
            results.append(report)
    return results


if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,indent=2))

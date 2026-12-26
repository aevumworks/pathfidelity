"""Native SVGO stroke-transform controls using original synthetic paths."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree

from stroke_transform_replay import markup, PATH, WIDTH, HEIGHT
from stroke_width_witness import witness

NODE = r"""
const {optimize, VERSION} = require('svgo');
if (VERSION !== '4.0.0') throw Error('Use pinned SVGO 4.0.0');
const source = require('node:fs').readFileSync(0, 'utf8');
let rows = [];
for (const enabled of [true,false]) {
  rows.push({enabled, svg:optimize(source,{plugins:[{
    name:'convertPathData',params:{applyTransformsStroked:enabled}
  }]}).data});
}
console.log(JSON.stringify(rows));
"""


def replay():
    from PIL import Image
    transforms = {"uniform":"scale(2)","anisotropic":"scale(2 1)",
                  "shear":"matrix(1 0 1 1 0 0)","rotation":"rotate(90 60 60)"}
    rows = []
    with tempfile.TemporaryDirectory(prefix="stroke-optimizer-") as td:
        root=Path(td)
        env={**os.environ,"INKSCAPE_PROFILE_DIR":str(root/"profile"),
             "XDG_CACHE_HOME":str(root/"cache")}
        def render(key,svg):
            src=root/(key+".svg"); out=root/(key+".png")
            src.write_text(svg,encoding="utf-8")
            subprocess.run(["inkscape",str(src),"--export-type=png",
                            f"--export-filename={out}",f"--export-width={WIDTH}",
                            f"--export-height={HEIGHT}"],check=True,capture_output=True,
                           env=env,timeout=30)
            with Image.open(out) as im:
                return im.convert("RGBA").tobytes()
        for name,transform in transforms.items():
            source=markup(PATH,transform=transform)
            ref=render(name+"-src",source)
            optimized=json.loads(subprocess.check_output(["node","-e",NODE],
                input=source,encoding="utf-8",timeout=30))
            condition=witness(PATH,[transform])
            for item in optimized:
                svg=item["svg"]
                node=ElementTree.fromstring(svg).find("{http://www.w3.org/2000/svg}path")
                if node is None:
                    raise ValueError("expected the original path element")
                got=render(name+"-"+str(item["enabled"]),svg)
                row={"case":name,"allow_stroked_transforms":item["enabled"],
                     "retained_transform":"transform" in node.attrib,
                     "stroke_width":node.get("stroke-width"),
                     "mid_edge_width_possible":condition["single_mid_edge_width_possible"],
                     "different_rgba_pixels":sum(ref[i:i+4]!=got[i:i+4]
                                                 for i in range(0,len(ref),4))}
                rows.append(row)
    return {"svgo":"4.0.0","plugin":"convertPathData","cases":rows}


if __name__=="__main__":
    print(json.dumps(replay(),indent=2))

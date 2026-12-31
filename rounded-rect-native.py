"""Render synthetic radius fixtures from the exact JS oracle; no source changes."""
from io import BytesIO
import json
import sys
import cairosvg
from PIL import Image

rows=[]
for case in json.load(sys.stdin):
    def alpha(source):
        with Image.open(BytesIO(cairosvg.svg2png(bytestring=source.encode("utf8")))) as im:
            return im.size,im.convert("RGBA").getchannel("A").tobytes()
    a,x=alpha(case["implicit"]);b,y=alpha(case["explicit"])
    assert a==b and len(x)==len(y)
    changed=sum(u!=v for u,v in zip(x,y))
    if case["name"].endswith("-control"):assert changed==0,(case["name"],changed)
    rows.append({"case":case["name"],"expected":case["expected"],"changed_alpha_pixels":changed})
print(json.dumps({"cairosvg":cairosvg.__version__,"rows":rows},sort_keys=True))

"""Render one exact candidate across all approved contexts; no user art or network."""
import argparse
import io
import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image
from palette_context_receipt import read,parse_json,resolved_inputs,review,sha

def render(data,renderer):
    if renderer=="resvg":
        import resvg_py
        return resvg_py.svg_to_bytes(svg_string=data.decode(),skip_system_fonts=True)
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/"source.svg";p=Path(tmp)/"out.png"
        f.write_bytes(data)
        subprocess.run(["inkscape",str(f),"--export-filename="+str(p)],check=True,capture_output=True,timeout=30)
        return p.read_bytes()

def capture(plan,raw,renderer):
    _,resolved=resolved_inputs(plan,raw)
    rows={}
    for state,data in resolved.items():
        with Image.open(io.BytesIO(render(data,renderer))) as source:
            image=source.convert("RGBA")
            samples={label:list(image.getpixel(tuple(xy))) for label,xy in plan["samples"].items()}
        rows[state]={"input_sha256":sha(data),"samples":samples}
    return {"asset_sha256":sha(raw),"states":rows}

def replay():
    root=Path(__file__).resolve().parent/"examples/palette-context"
    plan=parse_json(read(root/"plan.json"))
    out={}
    for name in ("asset","default","preserve-ids","flat-control"):
        raw=read(root/(name+".svg"))
        for renderer in ("inkscape","resvg"):
            o=capture(plan,raw,renderer)
            r=review(plan,raw,o)
            out[name+"/"+renderer]={"observed":o,"receipt":r}
    return out

if __name__=="__main__":
    print(json.dumps(replay(),indent=2,sort_keys=True))

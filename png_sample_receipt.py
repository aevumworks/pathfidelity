"""Compare native decoded RGB samples and independent PNG colour declarations."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct
from png_colour_receipt import inventory, compare as compare_chunks, bounded

def observe(data):
    from PIL import Image
    meta=inventory(data)
    width,height,depth,colour,comp,filt,inter=struct.unpack(">IIBBBBB",data[16:29])
    if not 0<width<=4096 or not 0<height<=4096 or width*height>4_000_000 or (depth,colour,comp,filt,inter)!=(8,2,0,0,0) or meta["palette_transparency"]:
        raise ValueError("expected bounded opaque noninterlaced RGB8 PNG")
    with Image.open(BytesIO(data)) as image:
        image.load()
        if image.mode!="RGB" or image.size!=(width,height):
            raise ValueError("native decoder shape or mode differs")
        samples=image.tobytes()
    if len(samples)!=width*height*3:raise ValueError("native sample extent differs")
    return (width,height),hashlib.sha256(samples).hexdigest()

def compare(a,b):
    x,y=observe(a),observe(b);declarations=compare_chunks(a,b)
    same=x==y
    return {"scope":"native_pillow_raw_rgb8_and_selected_png_colour_declarations",
            "matches":same and declarations["colour_declarations_match"],
            "sample_dimensions_match":x[0]==y[0],"decoded_rgb_matches":same,
            "compressed_idat_matches":declarations["compressed_idat_matches"],
            "colour_declarations_match":declarations["colour_declarations_match"],
            "changed_colour_chunks":declarations["changed_colour_chunks"]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("approved",type=Path);p.add_argument("received",type=Path);a=p.parse_args()
    try:r=compare(bounded(a.approved),bounded(a.received))
    except ImportError:p.exit(2,"optional Pillow dependency required\n")
    except (ValueError,OSError,struct.error):p.exit(2,"RGB8 review unavailable\n")
    print(json.dumps(r,indent=2));return int(not r["matches"])
if __name__=="__main__":raise SystemExit(main())

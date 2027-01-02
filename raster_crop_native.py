"""Native ImageMagick crop on a coordinate-coded synthetic raster."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from raster_crop_receipt import review,geometry


def fixture():
    values=[v for y in range(12) for x in range(12) for v in (x*19,y*19,(x*17+y*11)%256)]
    return b"P3\n12 12\n255\n"+b" ".join(str(x).encode() for x in values)+b"\n"


def replay(magick):
    source=fixture()
    results=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"source.ppm";path.write_bytes(source)
        def crop(w,h,x,y):
            return subprocess.check_output([magick,str(path),"-crop",f"{w}x{h}+{x}+{y}","+repage","-depth","8","-compress","none","ppm:-"])
        for w,h in (("4.4","3.4"),("4.7","3.7"),("4.5","3.5")):
            for x in ("1.4","1.7","2.5"):
                for y in ("1.4","1.7","2.5"):
                    native=crop(w,h,x,y);row={"width":w,"height":h,"x":x,"y":y}
                    for policy in ("nearest-away","toward-zero"):
                        plan={**row,"size_policy":"nearest-away","offset_policy":policy}
                        # Do not reuse a mutable result row as the plan.
                        plan={k:plan[k] for k in ("width","height","x","y","size_policy","offset_policy")}
                        expected=geometry(plan,12,12)
                        verdict=review(plan,source,native)
                        fixed=review(plan,source,crop(*map(str,expected)))
                        if not fixed["matched"]:raise ValueError("explicit crop fails")
                        row[policy]={"native":verdict,"integral_control":True}
                    results.append(row)
        if path.read_bytes()!=source:raise ValueError("source changed")
    return results


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--magick",default="magick");a=p.parse_args()
    print(json.dumps(replay(a.magick),sort_keys=True))

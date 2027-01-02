"""Actual ImageMagick diagnostic raster, no ordinary photo or geometry data."""
import argparse
import json
import subprocess
from raster_offset_receipt import review,expected_position


def replay(magick):
    def render(x,y):
        def signed(v):return v if v.startswith(("+","-")) else "+"+v
        return subprocess.check_output([magick,"-size","11x11","xc:black","(",
                        "-size","1x1","xc:white",")","-gravity","center","-geometry",
                        signed(x)+signed(y),"-composite","-depth","8","-compress","none","ppm:-"])
    results=[]
    for x in ("-2.7","-2.4","-0.5","0.5","2.4","2.7"):
        for y in ("-2.7","-2.4","-0.5","0.5","2.4","2.7"):
            raw=render(x,y)
            row={"x":x,"y":y}
            for policy in ("nearest-away","toward-zero"):
                plan={"size":11,"x":x,"y":y,"policy":policy}
                verdict=review(plan,raw)
                _,ix,iy=expected_position(plan)
                control=review(plan,render(str(ix-5),str(iy-5)))
                if not control["matched"]:raise ValueError("explicit integer placement differs")
                row[policy]={"native":verdict,"integer_control":True}
            results.append(row)
    return results


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--magick",default="magick");a=p.parse_args()
    print(json.dumps(replay(a.magick),sort_keys=True))

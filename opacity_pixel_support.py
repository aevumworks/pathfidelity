"""Conservative shared raster-cell witness for axis-aligned rectangle fills."""
import argparse
from fractions import Fraction as F
from itertools import combinations
import json
from math import floor,ceil
import re


def rect(values):
    if len(values)!=4 or any(not re.fullmatch(r"-?\d{1,7}(?:\.\d{1,12})?",str(v)) for v in values):
        raise ValueError("need four bounded decimal output-pixel coordinates")
    x0,y0,x1,y1=map(F,map(str,values))
    if x1<=x0 or y1<=y0:raise ValueError("need a positive rectangle")
    return x0,y0,x1,y1


def intersection(a,b):
    return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))


def raster_box(a):
    return (floor(a[0]),floor(a[1]),ceil(a[2]),ceil(a[3]))


def inspect(rectangles):
    if not 2<=len(rectangles)<=128:raise ValueError("need between 2 and 128 rectangles")
    boxes=list(map(rect,rectangles))
    # Conservative raster footprints are invariant for every comparison.
    # Compute them once per rectangle, not twice per pair. Preserve
    # pair order and the exact rational interior intersection separately.
    footprints=list(map(raster_box,boxes))
    pairs=[]
    for i,j in combinations(range(len(boxes)),2):
        a,b=boxes[i],boxes[j]
        count=intersection(footprints[i],footprints[j])
        if count:
            pairs.append({"rectangles":[i+1,j+1],"interior_overlap":str(intersection(a,b)),
                          "shared_unit_cells":count})
    return {"possible_shared_pixel_support":bool(pairs),"pairs":pairs}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rect",nargs=4,action="append",required=True,metavar=("X0","Y0","X1","Y1"))
    a=p.parse_args(argv)
    try:r=inspect(a.rect)
    except ValueError as exc:p.exit(2,f"Cannot inspect: {exc}\n")
    print(json.dumps(r,indent=2))
    return 1 if r["possible_shared_pixel_support"] else 0


if __name__=="__main__":raise SystemExit(main())

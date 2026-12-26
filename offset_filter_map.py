"""Map a sole explicit user-space feOffset and filter region through path flattening."""
import argparse
from fractions import Fraction
import json
import re
from affine_path import NUMBER
from pathsyntax import decimal_token
from mask_map import remap as map_region


def geometric_candidate(path, transforms, region, offset):
    if (not isinstance(offset,(tuple,list)) or len(offset)!=2 or
            any(not isinstance(v,str) or len(v)>32 or not re.fullmatch(NUMBER,v) for v in offset)):
        raise ValueError("expected explicit decimal dx,dy")
    mapped=map_region(path,transforms,region)
    a,b,c,d,_,_=map(Fraction,mapped["geometry_matrix"])
    dx,dy=map(Fraction,offset)
    # An offset is a vector, not a point: no translation component.
    out=[decimal_token(a*dx+c*dy),decimal_token(b*dx+d*dy)]
    if sum(map(len,out))>2048:
        raise ValueError("mapped offset exceeds output budget")
    return {"path":mapped["path"],"geometry_matrix":mapped["geometry_matrix"],
            "filter_region":mapped["mask_region"],"offset":dict(zip(("dx","dy"),out))}


def remap(path, transforms, region, offset):
    result=geometric_candidate(path,transforms,region,offset)
    a,b,c,d,_,_=map(Fraction,result["geometry_matrix"])
    # This raster-calibrated pilot deliberately refuses rotations/reflections:
    # the geometric candidate was not equivalent in the native fixture.
    if b != 0 or c != 0 or a <= 0 or d <= 0:
        raise ValueError("only positive axis-aligned scale/translation supported; keep transform")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--transform",action="append",default=[])
    p.add_argument("--region",nargs=4,required=True)
    p.add_argument("--offset",nargs=2,required=True)
    a=p.parse_args()
    try:
        result=remap(a.path,a.transform,a.region,a.offset)
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result))


if __name__=="__main__":
    main()

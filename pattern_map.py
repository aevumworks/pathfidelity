"""Map an explicitly user-space SVG pattern through supported linear-path flattening."""
import argparse
from fractions import Fraction
import json

from affine_path import IDENTITY, flatten, parse_list, product
from pathsyntax import decimal_token


def remap(path, transforms, pattern_transform=None):
    result=flatten(path,transforms)
    target=tuple(map(Fraction,result["matrix"]))
    old=IDENTITY
    if pattern_transform is not None:
        matrices=parse_list(pattern_transform)
        if len(matrices)>16:
            raise ValueError("too many pattern transforms")
        for m in matrices:
            old=product(old,m)
    if old[0]*old[3]-old[1]*old[2]==0:
        raise ValueError("singular pattern transform")
    mapped=product(target,old)
    try:
        literal="matrix("+" ".join(map(decimal_token,mapped))+")"
        if len(literal)>2048:
            literal=None
    except ValueError:
        literal=None
    return {"path":result["path"],"geometry_matrix":result["matrix"],
            "pattern_matrix":[str(x) for x in mapped],"svg_pattern_transform":literal}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--transform",action="append",default=[])
    p.add_argument("--pattern-transform",help="explicit existing user-space pattern transform")
    a=p.parse_args()
    try:
        result=remap(a.path,a.transform,a.pattern_transform)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result))
    return 0 if result["svg_pattern_transform"] is not None else 1


if __name__=="__main__":
    raise SystemExit(main())

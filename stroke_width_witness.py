"""Exact necessary middle-edge stroke-width condition after affine flattening."""
import argparse
from fractions import Fraction
import json

from affine_path import flatten
from pathsyntax import parse


def witness(path, transforms):
    flat = flatten(path, transforms)  # Existing bounded linear-ring validation.
    a,b,c,d,_,_ = map(Fraction, flat["matrix"])
    det2 = (a*d-b*c)**2
    rows = []
    for ring_no, ring in enumerate(parse(path)):
        for edge_no, (u,v) in enumerate(zip(ring, ring[1:]+ring[:1])):
            x,y = v[0]-u[0],v[1]-u[1]
            if x == y == 0:
                continue  # Redundant closing point has no middle edge.
            ax,ay = a*x+c*y,b*x+d*y
            ratio2 = det2*(x*x+y*y)/(ax*ax+ay*ay)
            rows.append({"ring":ring_no+1,"edge":edge_no+1,
                         "width_scale_squared":str(ratio2)})
    values = {row["width_scale_squared"] for row in rows}
    return {"flattened_path":flat["path"], "edges":rows,
            "single_mid_edge_width_possible":len(values)==1,
            "scale_squared":next(iter(values)) if len(values)==1 else None}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path")
    p.add_argument("--transform",action="append",required=True)
    args=p.parse_args()
    try:
        result=witness(args.path,args.transform)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result,indent=2))
    return int(not result["single_mid_edge_width_possible"])


if __name__=="__main__":
    raise SystemExit(main())

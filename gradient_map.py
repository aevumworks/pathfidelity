"""Map an explicitly specified objectBoundingBox gradient through linear-path flattening."""
import argparse
from fractions import Fraction as F
import json

from affine_path import IDENTITY, flatten, parse_list, product
from pathsyntax import parse, decimal_token


def bounds(path):
    points=[point for ring in parse(path) for point in ring]
    xs,ys=zip(*points);x,y=min(xs),min(ys)
    w,h=max(xs)-x,max(ys)-y
    if w<=0 or h<=0:raise ValueError('degenerate geometry bounds')
    return (w,F(0),F(0),h,x,y)


def inverse_box(b):
    w,_,_,h,x,y=b
    return (1/w,F(0),F(0),1/h,-x/w,-y/h)


def remap(path, transforms, gradient_transform=None):
    result=flatten(path,transforms)
    t=tuple(map(F,result['matrix']))
    source_box,target_box=bounds(path),bounds(result['path'])
    g=IDENTITY
    if gradient_transform is not None:
        matrices=parse_list(gradient_transform)
        if len(matrices)>16:raise ValueError('too many gradient transforms')
        for m in matrices:g=product(g,m)
    if g[0]*g[3]-g[1]*g[2]==0:raise ValueError('singular gradient transform')
    # New-box * new-gradient = path-transform * old-box * old-gradient.
    mapped=product(inverse_box(target_box),product(t,product(source_box,g)))
    try:
        literal='matrix('+' '.join(map(decimal_token,mapped))+')'
        if len(literal)>2048:literal=None
    except ValueError:
        # Fractions are exact evidence but not valid SVG numeric tokens.
        literal=None
    return {'path':result['path'],'geometry_matrix':result['matrix'],
            'gradient_matrix':[str(x) for x in mapped],'svg_gradient_transform':literal}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path');p.add_argument('--transform',action='append',default=[])
    p.add_argument('--gradient-transform',help='explicit existing objectBoundingBox transform list')
    args=p.parse_args()
    try:result=remap(args.path,args.transform,args.gradient_transform)
    except ValueError as exc:p.error(str(exc))
    print(json.dumps(result));return 0 if result['svg_gradient_transform'] is not None else 1


if __name__=='__main__':raise SystemExit(main())

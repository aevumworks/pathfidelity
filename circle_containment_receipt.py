"""Check exact rational circle containment, independent of the proposing algorithm."""
import argparse,hashlib,json
from fractions import Fraction
from pathlib import Path

def rational(x):
    if not isinstance(x,str) or not 1<=len(x)<=128:raise ValueError("bounded rational string required")
    return Fraction(x)
def review(points,circle):
    if not isinstance(points,list) or not 1<=len(points)<=100000:raise ValueError("bounded point set")
    if not isinstance(circle,dict) or set(circle)!={"center","radius"} or not isinstance(circle["center"],list) or len(circle["center"])!=2:raise ValueError("circle fields")
    cx,cy=map(rational,circle["center"]);radius=rational(circle["radius"])
    if radius<0:raise ValueError("nonnegative radius")
    radius2=radius*radius;outside=[];maximum=Fraction(0)
    for i,p in enumerate(points):
        if not isinstance(p,list) or len(p)!=2:raise ValueError("point")
        x,y=map(rational,p);excess=(x-cx)**2+(y-cy)**2-radius2
        if excess>0:outside.append(i);maximum=max(maximum,excess)
    return {"match":not outside,"outside_indices":outside,"max_squared_excess":str(maximum)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("points",type=Path);p.add_argument("circle",type=Path);p.add_argument("--require-points-sha256",required=True);a=p.parse_args()
    try:
        with a.points.open("rb") as f:raw=f.read(16*1024*1024+1)
        if len(raw)>16*1024*1024 or hashlib.sha256(raw).hexdigest()!=a.require_points_sha256:raise ValueError("point pin")
        with a.circle.open("rb") as f:b=f.read(4097)
        if len(b)>4096:raise ValueError("circle budget")
        r=review(json.loads(raw),json.loads(b))
    except (ValueError,OSError,TypeError,ZeroDivisionError):p.exit(2,"circle evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["match"])
if __name__=="__main__":raise SystemExit(main())

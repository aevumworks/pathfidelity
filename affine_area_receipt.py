"""Exact area and degeneracy of axis-aligned rectangles after affine transforms."""
import argparse,hashlib,json,math
from pathlib import Path

def integer(x):return type(x) is int and abs(x)<=10**6

def reference(plan):
    if type(plan) is not dict or set(plan)!={'rect','matrix'}:raise ValueError('explicit affine plan')
    rect,m=plan['rect'],plan['matrix']
    if type(rect) is not list or len(rect)!=4 or type(m) is not list or len(m)!=6 or not all(map(integer,rect+m)):
        raise ValueError('bounded integer geometry')
    x0,y0,x1,y1=rect;a,b,c,d,e,f=m
    if x0>=x1 or y0>=y1:raise ValueError('positive source rectangle')
    points=[[a*x+c*y+e,b*x+d*y+f] for x,y in [(x0,y0),(x1,y0),(x0,y1),(x1,y1)]]
    det=a*d-b*c
    width=x1-x0;height=y1-y0
    area=abs(det)*width*height
    # Independently cross-check perimeter shoelace, using UL/UR/LR/LL order.
    path=[points[i] for i in (0,1,3,2)]
    twice=sum(x*y2-x2*y for (x,y),(x2,y2) in zip(path,path[1:]+path[:1]))
    if abs(twice)!=2*area:raise ValueError('inconsistent independent reference')
    return dict(points=points,determinant=det,rank=2 if det else int(any((a,b,c,d))),area=area,empty=(area==0))

def review(plan,actual):
    ref=reference(plan)
    if type(actual) is not dict or set(actual)!={'points','area','empty'} or type(actual['empty']) is not bool or type(actual['area']) not in (int,float) or actual['area']>10**26 or not math.isfinite(actual['area']) or actual['area']<0 or type(actual['points']) is not list or len(actual['points'])!=4 or any(type(p) is not list or len(p)!=2 or any(type(x) is not int for x in p) for p in actual['points']):
        raise ValueError('four ordered integer points, finite area and empty bool')
    fields={k:ref[k]==actual[k] for k in ('points','empty')}
    fields['area']=math.isclose(actual['area'],ref['area'],rel_tol=1e-9,abs_tol=1e-8)
    return {**ref,'observed_area':actual['area'],'observed_empty':actual['empty'],'fields':fields,'matched':all(fields.values())}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('actual',type=Path);p.add_argument('--plan-sha256',required=True);a=p.parse_args()
    def read(path):
        with path.open('rb') as f:b=f.read(65537)
        if len(b)>65536:raise ValueError('byte budget')
        return b
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate key')
            d[k]=v
        return d
    try:
        raw=read(a.plan)
        if hashlib.sha256(raw).hexdigest()!=a.plan_sha256:raise ValueError('plan pin')
        r=review(json.loads(raw,object_pairs_hook=unique),json.loads(read(a.actual),object_pairs_hook=unique))
    except (ValueError,OSError,TypeError,RecursionError):p.exit(2,'affine evidence unavailable\n')
    print(json.dumps(r,sort_keys=True));return int(not r['matched'])
if __name__=='__main__':raise SystemExit(main())

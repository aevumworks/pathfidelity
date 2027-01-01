"""Independent world-space bounds of explicitly active triangle vertices."""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path


def num(x):
    if type(x) not in (int,float) or not -1e12<=x<=1e12 or not math.isfinite(x):
        raise ValueError('bounded finite coordinate required')
    return Fraction(x)


def bounds(plan):
    if type(plan) is not dict or set(plan)!={'positions','indices','start','count','matrix'}:
        raise ValueError('expected triangle draw plan')
    positions=plan['positions'];indices=plan['indices'];start=plan['start'];count=plan['count'];matrix=plan['matrix']
    if type(positions) is not list or not 3<=len(positions)<=100_000 or any(type(p) is not list or len(p)!=3 for p in positions):
        raise ValueError('positions required')
    positions=[tuple(num(v) for v in p) for p in positions]
    if indices is None:indices=range(len(positions))
    elif type(indices) is not list or len(indices)>300_000 or any(type(i) is not int or not 0<=i<len(positions) for i in indices):raise ValueError('bounded index roster')
    if type(start) is not int or type(count) is not int or start<0 or count<3 or start%3 or count%3 or start+count>len(indices):
        raise ValueError('nonempty triangle-aligned draw range required')
    if type(matrix) is not list or len(matrix)!=16:raise ValueError('column-major affine matrix required')
    m=list(map(num,matrix))
    if [m[i] for i in (3,7,11,15)]!=[0,0,0,1]:raise ValueError('affine matrix only')
    selected=set(indices[start:start+count]);lo=None;hi=None
    for i in selected:
        p=positions[i];world=[sum(m[j+4*k]*p[k] for k in range(3))+m[j+12] for j in range(3)]
        lo=world[:] if lo is None else [min(a,b) for a,b in zip(lo,world)]
        hi=world[:] if hi is None else [max(a,b) for a,b in zip(hi,world)]
    return dict(min=list(map(float,lo)),max=list(map(float,hi)),active_vertices=len(selected),triangle_count=count//3)


def compare(plan,actual,absolute=0.0):
    b=bounds(plan)
    if type(actual) is not dict or set(actual)!={'min','max'} or any(type(actual[k]) is not list or len(actual[k])!=3 for k in ('min','max')):
        raise ValueError('expected three-dimensional bound evidence')
    tol=num(absolute)
    if tol<0:raise ValueError('nonnegative coordinate tolerance required')
    differences=[]
    for k in ('min','max'):
        for axis,(x,y) in enumerate(zip(b[k],actual[k])):
            # Compare exact supplied representations; expected report has
            # one rounding from mathematical affine extent to binary64.
            if abs(Fraction(x)-num(y))>tol:differences.append([k,axis])
    return dict(expected=b,actual=actual,differences=differences,matched=not differences)


def read(path,pin=None):
    with Path(path).open('rb') as f:data=f.read(32*1024*1024+1)
    if len(data)>32*1024*1024 or (pin is not None and hashlib.sha256(data).hexdigest()!=pin):raise ValueError('plan pin or byte budget')
    return json.loads(data)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan');p.add_argument('actual');p.add_argument('--plan-sha256',required=True);p.add_argument('--absolute',type=float,default=0);a=p.parse_args()
    try:r=compare(read(a.plan,a.plan_sha256),read(a.actual),a.absolute)
    except (ValueError,TypeError,OSError):p.exit(2,'bound evidence unavailable\n')
    print(json.dumps(r,sort_keys=True));return int(not r['matched'])
if __name__=='__main__':raise SystemExit(main())

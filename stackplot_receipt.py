"""Check zero-baseline stacked-area sample envelopes against approved nonnegative integer/null data."""
import argparse
import hashlib
import json
import math
from pathlib import Path

MAX_CELLS=100000
MAX_BYTES=16*1024*1024
MAX_EXACT=2**53-1

def expected(layers):
    if type(layers) is not list or not layers or type(layers[0]) is not list or not layers[0]:
        raise ValueError("nonempty series required")
    n=len(layers[0])
    if len(layers)*n>MAX_CELLS:raise ValueError("cell budget")
    totals=[0]*n; known=[True]*n; result=[]
    for row in layers:
        if type(row) is not list or len(row)!=n:raise ValueError("rectangular data required")
        runs=[];cur=[]
        for x,v in enumerate(row):
            if v is not None and (type(v) is not int or not 0<=v<=MAX_EXACT):raise ValueError("exact nonnegative integers or null required")
            if v is None:known[x]=False
            if not known[x]:
                if cur:runs.append(cur);cur=[]
                continue
            lo=totals[x];totals[x]+=v
            if totals[x]>MAX_EXACT:raise ValueError("exact cumulative integer budget")
            cur.append([x,lo,totals[x]])
        if cur:runs.append(cur)
        result.append(runs)
    return result

def capture(polygons):
    """Summarize original Matplotlib collection vertices, not raster pixels."""
    result=[]
    for polygon in polygons:
        runs=[]
        for path in polygon.get_paths():
            byx={}
            for xx,yy in path.vertices:
                x,y=float(xx),float(yy)
                if not math.isfinite(x) or not math.isfinite(y):raise ValueError("nonfinite vertex")
                byx.setdefault(x,[]).append(y)
            runs.append([[x,min(ys),max(ys)] for x,ys in sorted(byx.items())])
        result.append(runs)
    return result

def review(layers,geometry):
    want=expected(layers)
    if type(geometry) is not list:raise ValueError("geometry list required")
    coords=0
    for layer in geometry:
        if type(layer) is not list:raise ValueError("path list required")
        for run in layer:
            if type(run) is not list or not run:raise ValueError("nonempty path required")
            last=-math.inf
            for row in run:
                coords+=1
                if coords>MAX_CELLS*2:raise ValueError("coordinate budget")
                if type(row) is not list or len(row)!=3 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>MAX_EXACT for v in row):
                    raise ValueError("bounded numeric envelope required")
                x,lo,hi=row
                if x<=last or lo>hi:raise ValueError("ordered x and bounds required")
                last=x
    return {"expected_layers":len(want),"observed_layers":len(geometry),
        "bad_layers":[i for i,(a,b) in enumerate(zip(want,geometry)) if a!=b],
        "matched":want==geometry}

def read(path):
    with path.open("rb") as f:data=f.read(MAX_BYTES+1)
    if len(data)>MAX_BYTES:raise ValueError("file budget")
    return data

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path);p.add_argument("geometry",type=Path)
    p.add_argument("--require-approved-sha256",required=True);a=p.parse_args(argv)
    try:
        raw=read(a.approved)
        if hashlib.sha256(raw).hexdigest()!=a.require_approved_sha256:raise ValueError("approval pin")
        result=review(json.loads(raw),json.loads(read(a.geometry)))
    except (OSError,ValueError,TypeError,OverflowError) as exc:
        print(json.dumps({"status":"unavailable","reason":type(exc).__name__}));return 2
    print(json.dumps(result,sort_keys=True));return 0 if result["matched"] else 1
if __name__=="__main__":raise SystemExit(main())

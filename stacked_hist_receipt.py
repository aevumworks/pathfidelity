"""Verify returned cumulative counts and actual stacked histogram bar rectangles independently."""
import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path

LIMIT=2**53-1
MAX_CELLS=100000
MAX_BYTES=16*1024*1024

def integer(value,nonnegative=False):
    if type(value) is not int or abs(value)>LIMIT or (nonnegative and value<0):
        raise ValueError("exact bounded integer required")
    return value

def expected(plan):
    if type(plan) is not dict or set(plan)!={"edges","groups","weights","bottom"}:
        raise ValueError("explicit histogram plan required")
    edges,groups,weights,bottom=(plan[k] for k in ("edges","groups","weights","bottom"))
    if any(type(v) is not list for v in (edges,groups,weights,bottom)) or len(edges)<2 or not groups or len(groups)!=len(weights) or len(bottom)!=len(edges)-1 or len(groups)*len(bottom)>MAX_CELLS:
        raise ValueError("shape/budget")
    for e in edges:integer(e)
    for b in bottom:integer(b)
    for l,r in zip(edges,edges[1:]):
        if not 0<r-l<=LIMIT:raise ValueError("strictly increasing exact bin widths")
    total=[0]*len(bottom);counts=[];rects=[];cells=0
    for values,ws in zip(groups,weights):
        if type(values) is not list or type(ws) is not list or len(values)!=len(ws):raise ValueError("sample/weight roster")
        cells+=len(values)
        if cells>MAX_CELLS:raise ValueError("sample budget")
        h=[0]*len(bottom)
        for v,w in zip(values,ws):
            integer(v);integer(w,True)
            if edges[0]<=v<=edges[-1]:
                i=min(bisect.bisect_right(edges,v)-1,len(bottom)-1)
                h[i]+=w;integer(h[i],True)
        row=[]
        for i,v in enumerate(h):
            base=integer(bottom[i]+total[i])
            total[i]=integer(total[i]+v,True)
            integer(base+v)
            row.append([edges[i],edges[i+1]-edges[i],base,v])
        counts.append(total[:]);rects.append(row)
    return {"cumulative":counts,"rectangles":rects}

def capture(counts,containers,orientation):
    if orientation not in ("vertical","horizontal"):raise ValueError("orientation")
    rows=[]
    for group in containers:
        rect=[]
        for p in group:
            x,w,y,h=map(float,(p.get_x(),p.get_width(),p.get_y(),p.get_height()))
            rect.append([x,w,y,h] if orientation=="vertical" else [y,h,x,w])
        rows.append(rect)
    return {"cumulative":[[float(v) for v in row] for row in counts],"rectangles":rows}

def inspect_observation(obs):
    if type(obs) is not dict or set(obs)!={"cumulative","rectangles"}:raise ValueError("observation fields")
    n=0
    def num(v):
        if type(v) not in (float,int) or not math.isfinite(v) or abs(v)>LIMIT:raise ValueError("finite bounded geometry")
    for key in ("cumulative","rectangles"):
        if type(obs[key]) is not list:raise ValueError("layer roster")
        for layer in obs[key]:
            if type(layer) is not list:raise ValueError("bin roster")
            for value in layer:
                n+=1
                if n>2*MAX_CELLS:raise ValueError("observation budget")
                if key=="cumulative":num(value)
                else:
                    if type(value) is not list or len(value)!=4:raise ValueError("rectangle fields")
                    for v in value:num(v)

def review(plan,actual):
    want=expected(plan);inspect_observation(actual)
    matches={k:want[k]==actual[k] for k in want}
    differences={k:[i for i,(a,b) in enumerate(zip(want[k],actual[k])) if a!=b] for k in want}
    return {"matched":all(matches.values()),"axes":matches,"different_layers":differences,
        "roster":{k:[len(want[k]),len(actual[k])] for k in want}}

def read(path):
    with path.open("rb") as f:raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError("file budget")
    return raw

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved",type=Path);p.add_argument("observed",type=Path)
    p.add_argument("--require-approved-sha256",required=True);a=p.parse_args(argv)
    try:
        raw=read(a.approved)
        if hashlib.sha256(raw).hexdigest()!=a.require_approved_sha256:raise ValueError("approval pin")
        report=review(json.loads(raw),json.loads(read(a.observed)))
    except (OSError,ValueError,TypeError,OverflowError) as e:
        print(json.dumps({"status":"unavailable","reason":type(e).__name__}));return 2
    print(json.dumps(report,sort_keys=True));return 0 if report["matched"] else 1
if __name__=="__main__":raise SystemExit(main())

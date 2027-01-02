"""Produce or independently verify an approved grayscale TV-L1 PNG delivery."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import re

LIMIT=4*1024*1024
MAX_SAMPLES=1000000
NAME=re.compile(r"[^/\\:\x00]{1,255}")
SHA=re.compile(r"[0-9a-f]{64}")


def bounded(path,limit):
    with path.open("rb") as stream:
        raw=stream.read(limit+1)
    if len(raw)>limit:
        raise ValueError("file byte budget")
    return raw


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    value={}
    for key,val in pairs:
        if key in value:raise ValueError("duplicate plan field")
        value[key]=val
    return value


def png(raw):
    import numpy as np
    from PIL import Image
    if (len(raw)<33 or raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[12:16]!=b"IHDR"
            or raw[24:26]!=b"\x08\x00"):
        raise ValueError("8-bit grayscale PNG required")
    w=int.from_bytes(raw[16:20],"big");h=int.from_bytes(raw[20:24],"big")
    if not 1<=w*h<=MAX_SAMPLES:
        raise ValueError("pixel budget")
    with Image.open(io.BytesIO(raw)) as im:
        if (im.format!="PNG" or im.mode!="L" or im.size!=(w,h)
                or getattr(im,"n_frames",1)!=1 or "transparency" in im.info):
            raise ValueError("single opaque grayscale frame required")
        return np.array(im,dtype=np.uint8)


def approved(path,pin):
    import numpy as np
    raw=bounded(path,LIMIT)
    if digest(raw)!=pin:raise ValueError("approved plan pin")
    plan=json.loads(raw,object_pairs_hook=unique)
    if type(plan)is not dict or set(plan)!={"frames","weight","max_gap_per_pixel"}:
        raise ValueError("explicit plan required")
    weight=plan["weight"];threshold=plan["max_gap_per_pixel"]
    if (type(weight) not in (int,float) or not .001<=weight<=1000 or
            type(threshold) not in (int,float) or not 0<=threshold<=1
            or not math.isfinite(weight) or not math.isfinite(threshold)):
        raise ValueError("bounded weight and threshold")
    rows=plan["frames"]
    if type(rows)is not list or not 1<=len(rows)<=64:
        raise ValueError("bounded ordered frame list")
    names=set();f=[]
    for row in rows:
        if type(row)is not dict or set(row)!={"name","sha256"}:
            raise ValueError("frame name and pin required")
        name=row["name"];sha=row["sha256"]
        if (type(name)is not str or not NAME.fullmatch(name) or name in (".","..")
                or name in names or type(sha)is not str or not SHA.fullmatch(sha)):
            raise ValueError("unique local file name and SHA required")
        names.add(name)
        raw=bounded(path.parent/name,LIMIT)
        if digest(raw)!=sha:raise ValueError("frame digest differs")
        data=png(raw)
        if (f and data.shape!=f[0].shape) or data.size*len(rows)>MAX_SAMPLES:
            raise ValueError("common shape and stack sample budget")
        f.append(data)
    return np.stack(f),float(weight),float(threshold)


def report(frames,pixels,dual,weight,threshold):
    """Recompute the bound on actual quantized pixels without solver imports."""
    import numpy as np
    m,h,w=frames.shape
    if pixels.shape!=(h,w) or len(dual)!=(2+m)*h*w*8:
        raise ValueError("output geometry or binary witness length")
    z=np.frombuffer(dual,dtype="<f8").reshape((2+m,h,w))
    p=z[:2];q=z[2:]
    if (not np.all(np.isfinite(z)) or np.any(np.hypot(p[0],p[1])>1)
            or np.any(np.abs(q)>weight)):
        raise ValueError("infeasible dual witness")
    f=frames.astype(np.float64)/255
    x=pixels.astype(np.float64)/255
    dx=np.diff(x,axis=1,append=x[:,-1:])
    dy=np.diff(x,axis=0,append=x[-1:,:])
    primal=float(np.hypot(dx,dy).sum()+weight*np.abs(x-f).sum())
    # Independently calculate K^T y with zero flux across the boundary.
    px=p[0].copy();py=p[1].copy();px[:,-1]=0;py[-1,:]=0
    at=(np.pad(px[:,:-1],((0,0),(1,0)))-px+
        np.pad(py[:-1,:],((1,0),(0,0)))-py+q.sum(axis=0))
    lower=float(-(q*f).sum()+np.minimum(at,0).sum())
    delta=(primal-lower)/(h*w)
    if not math.isfinite(delta) or delta < -1e-9:
        raise ValueError("invalid numerical gap")
    # Do not silently accept a negative value as proof of exactness; report
    # clamped tiny floating-point noise and an explicit numerical bound.
    return {"match":max(0,delta)<=threshold,"gap_per_pixel":max(0,delta),
            "primal":primal,"dual_lower_bound":lower,
            "threshold":threshold,"shape":[h,w]}


def check(frames,weight,threshold,raw,dual):
    result=report(frames,png(raw),dual,weight,threshold)
    result.update({"png_sha256":digest(raw),"dual_sha256":digest(dual)})
    return result


def produce(frames,weight,threshold,iterations):
    import numpy as np
    from PIL import Image
    from tvl1_reference import solve
    x,_,p,q=solve(frames,weight,iterations,return_dual=True)
    # Strict numerical feasibility margin on emitted witness.
    dual=(np.concatenate([p,q],axis=0)*(1-1e-12)).astype("<f8").tobytes()
    out=io.BytesIO()
    Image.fromarray(np.rint(x*255).astype(np.uint8)).save(out,format="PNG")
    raw=out.getvalue()
    result=check(frames,weight,threshold,raw,dual)
    return raw,dual,result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("produce","verify"))
    p.add_argument("plan",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--plan-sha256",required=True)
    p.add_argument("--iterations",type=int,default=500)
    a=p.parse_args()
    try:
        frames,weight,threshold=approved(a.plan,a.plan_sha256)
        if a.mode=="produce":
            raw,dual,result=produce(frames,weight,threshold,a.iterations)
            if result["match"]:
                a.output.mkdir(exist_ok=False)
                for name,b in (("result.png",raw),("dual.bin",dual)):
                    with (a.output/name).open("xb") as stream:stream.write(b)
                if (bounded(a.output/"result.png",LIMIT)!=raw or
                        bounded(a.output/"dual.bin",len(dual))!=dual):
                    raise ValueError("file readback differs")
        else:
            raw=bounded(a.output/"result.png",LIMIT)
            m,h,w=frames.shape
            dual=bounded(a.output/"dual.bin",(m+2)*h*w*8)
            result=check(frames,weight,threshold,raw,dual)
    except (ValueError,TypeError,OSError,RuntimeError,RecursionError,OverflowError,ImportError):
        p.exit(2,"TV-L1 PNG evidence unavailable or write failed; review any partial new output\n")
    print(json.dumps(result,sort_keys=True))
    return int(not result["match"])

if __name__=="__main__":
    raise SystemExit(main())

"""Actual OpenCV TV-L1 controls and independently bounded NumPy reference."""
import json
import cv2
import numpy as np
from tvl1_reference import solve


def replay():
    rows=[];controls=[]
    for count in (3,5,10,20):
        for position in ("first","last"):
            frames=np.full((count,8,8),128,dtype=np.uint8)
            frames[0 if position=="first" else -1]=0
            for iterations in (28,29,30,31,32,500,501,1000,1001):
                out=np.empty((8,8),dtype=np.uint8)
                cv2.denoise_TVL1(list(frames),out,1.0,iterations)
                rows.append({"frames":count,"outlier":position,"iterations":iterations,
                             "center":int(out[4,4]),"max_error":int(np.max(np.abs(out.astype(np.int16)-128)))})
            x,receipt=solve(frames,iterations=500)
            err=float(np.max(np.abs(x*255-128)))
            if err>.01 or abs(receipt["gap"])>1e-5:
                raise RuntimeError("constant analytic reference did not converge in fixture")
            controls.append({"frames":count,"outlier":position,
                             "max_error":round(err,10),"gap":round(receipt["gap"],10)})
    f=np.random.default_rng(123).integers(0,256,(5,8,8),dtype=np.uint8)
    _,early=solve(f,iterations=10)
    _,late=solve(f,iterations=1000)
    if not (late["gap"]>=-1e-7 and late["gap"]<.01 and late["gap"]<early["gap"]):
        raise RuntimeError("nonconstant fixture certificate")
    certificates=[{k:(round(v,8) if type(v)is float else v) for k,v in r.items()} for r in (early,late)]
    return {"opencv":cv2.__version__,"numpy":np.__version__,"native":rows,"nonconstant_certificates":certificates,
            "reference":controls}

if __name__=="__main__":
    print(json.dumps(replay(),sort_keys=True,separators=(",",":")))

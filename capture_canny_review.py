"""Capture complete edge rosters from the isolated CPU diagnostic only."""
import argparse
import json
import cv2
import numpy as np
from canny_isolated_receipt import scaled
from rect_quad_review import read, digest, decode

def capture(raw):
    cv2.setNumThreads(1)
    result=[]
    for case in decode(raw)["cases"]:
        mode=case["mode"]
        cv2.setUseOptimized(mode!="optimized-off")
        cv2.ipp.setUseIPP(mode=="optimized-ipp")
        w=case["width"]; l2=case["l2"]
        args=(case["dx"],case["dy"],case["threshold"])
        row={"id":case["id"],"ipp_enabled":bool(cv2.ipp.useIPP())}
        for label,(dx,dy,t) in (("native",args),("halved",scaled(*args,l2))):
            x=np.zeros((5,w),dtype=np.int16);y=x.copy()
            x[2,w//2]=dx;y[2,w//2]=dy
            raw_out=cv2.Canny(x,y,t,t,L2gradient=l2)
            row[label]={"shape":list(raw_out.shape),"dtype":str(raw_out.dtype),"edges":np.argwhere(raw_out!=0).tolist()}
        result.append(row)
    return {"schema":"canny-isolated-output-v1","plan_sha256":digest(raw),"decisions":result}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("plan");a=p.parse_args()
    print(json.dumps(capture(read(a.plan)),sort_keys=True,indent=2))

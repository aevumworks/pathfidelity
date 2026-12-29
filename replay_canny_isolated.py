"""Real CPU OpenCV Canny with one isolated interior gradient pixel."""
import itertools
import json
import cv2
import numpy as np
from canny_isolated_receipt import expected,scaled

GRADIENTS=(-32768,-32766,-20000,0,20000,32766)

def observed(dx,dy,threshold,l2,width):
    x=np.zeros((5,width),dtype=np.int16);y=x.copy()
    center=(2,width//2)
    x[center]=dx;y[center]=dy
    out=cv2.Canny(x,y,threshold,threshold,L2gradient=l2)
    return bool(out[center]),int(np.count_nonzero(out)),str(out.dtype)

def observe():
    cv2.setNumThreads(1)
    counts={}
    for mode,width,l2 in itertools.product(("optimized-off","optimized-ipp","optimized-noipp"),(5,32,65),(False,True)):
        cv2.setUseOptimized(mode!="optimized-off")
        cv2.ipp.setUseIPP(mode=="optimized-ipp")
        ipp=bool(cv2.ipp.useIPP())
        thresholds=(0,30000,32766) if l2 else (0,30000,65534)
        r={"cases":0,"native_mismatch":0,"scaled_mismatch":0,"native_false_negative":0,"native_false_positive":0,"scaled_tie_mismatch":0,"ipp_enabled":ipp}
        for dx,dy,t in itertools.product(GRADIENTS,GRADIENTS,thresholds):
            wanted=expected(dx,dy,t,l2)
            target=(wanted,int(wanted),"uint8")
            native=observed(dx,dy,t,l2,width)
            a,b,c=scaled(dx,dy,t,l2)
            control=observed(a,b,c,l2,width)
            r["cases"]+=1
            r["native_mismatch"]+=native!=target
            r["native_false_negative"]+=wanted and not native[0]
            r["native_false_positive"]+=not wanted and native[0]
            r["scaled_mismatch"]+=control!=target
            tie=(dx*dx+dy*dy==t*t if l2 else abs(dx)+abs(dy)==t)
            r["scaled_tie_mismatch"]+=control!=target and tie
        key=f"{mode}/width={width}/l2={int(l2)}"
        counts[key]=r
    return {"opencv":cv2.__version__,"numpy":np.__version__,"cases":counts}
if __name__=="__main__":print(json.dumps(observe(),sort_keys=True,indent=2))

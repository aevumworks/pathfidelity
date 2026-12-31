"""Real OpenCV circles on invented scaled point sets; normalized control."""
from fractions import Fraction
import json,math
from circle_containment_receipt import review

def replay():
    import cv2,numpy as np
    rows=[]
    for shape,vertices in (("equilateral",[(0,0),(1,0),(.5,math.sqrt(3)/2)]),
                           ("acute",[(0,0),(1,0),(.6,.8)]),
                           ("right",[(0,0),(1,0),(0,1)]),("collinear",[(0,0),(.5,0),(1,0)])):
        for scale in (1,.1,.02,.01,.001,.0001):
            coords=np.asarray(vertices,dtype=np.float64)*scale
            points=coords.astype(np.float32)
            exact=[[str(Fraction.from_float(float(t))) for t in v] for v in points]
            for method in ("raw","normalized"):
                c,r=cv2.minEnclosingCircle(points if method=="raw" else (points.astype(np.float64)/scale).astype(np.float32))
                if method=="normalized":c=tuple(float(x)*scale for x in c);r=float(r)*scale
                out={"center":[str(Fraction.from_float(float(t))) for t in c],"radius":str(Fraction.from_float(float(r)))}
                rows.append({"shape":shape,"scale":str(scale),"method":method,"points":exact,"circle":out,"receipt":review(exact,out)})
    return {"opencv":cv2.__version__,"numpy":np.__version__,"cases":rows}
if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,separators=(",",":")))

"""Synthetic planar lens image-coordinate controls against OpenCV's native projector."""
import json
import sys
import cv2
import numpy as np
from radial_lens_receipt import review


def run(fx,fy,cx,cy,k):
    points=[{"id":f"{i}:{j}","xy":[cx+i*fx//10,cy+j*fy//10]}
            for i in (-6,-3,0,3,6) for j in (-6,-3,0,3,6)]
    plan={"fx":fx,"fy":fy,"cx":cx,"cy":cy,"k":k,"atol":"0.000001","points":points}
    # Invented normalized image-plane grid at unit depth, no measured scene.
    locations=np.array([[(p["xy"][0]-cx)/fx,(p["xy"][1]-cy)/fy,1.] for p in points],dtype=np.float64)
    K=np.array([[fx,0,cx],[0,fy,cy],[0,0,1]],dtype=np.float64)
    d=np.array([float(k[0]),float(k[1]),0,0,float(k[2])],dtype=np.float64)
    native,_=cv2.projectPoints(locations,np.zeros(3),np.zeros(3),K,d)
    actual={"points":[{"id":p["id"],"xy":[format(float(x),".12g") for x in pair]}
                      for p,pair in zip(points,native[:,0])]}
    correct=review(plan,actual)
    assert correct["matched"]
    identity=review(plan,{"points":points})
    if any(float(v)!=0 for v in k):assert not identity["matched"]
    else:assert identity["matched"]
    return plan,actual,{"points":len(points),"correct":correct["matched"],
                        "identity_changed":identity["different"]}


def replay():
    out=[]
    for fx,fy,cx,cy in [(500,500,400,300),(600,450,360,250),(800,350,215,175)]:
        for k in [[0,0,0],["-0.15","0.02","0.001"],["0.08","0.03","-0.002"],[0,0,"0.05"]]:
            plan,actual,result=run(fx,fy,cx,cy,k)
            out.append({"fx":fx,"fy":fy,"cx":cx,"cy":cy,"k":k,**result})
    return {"opencv":cv2.__version__,"numpy":np.__version__,"cases":out}


if __name__=="__main__":
    if sys.argv[1:]==["--demo"]:
        p,a,_=run(600,450,360,250,["-0.15","0.02","0.001"])
        print(json.dumps({"plan":p,"actual":a},sort_keys=True,indent=2))
    elif not sys.argv[1:]:print(json.dumps(replay(),sort_keys=True,indent=2))
    else:raise SystemExit("unknown argument")

"""Native producer and independent area-based capture for real batch review."""
import json
from hashlib import sha256
from itertools import product, combinations
from pathlib import Path
import pymupdf as pm

def area2(a,b,c):
    return abs(a[0]*(b[1]-c[1])+b[0]*(c[1]-a[1])+c[0]*(a[1]-b[1]))

def expected(q,r):
    total=area2(q[0],q[1],q[2])+area2(q[0],q[2],q[3])
    return all(sum(area2(q[i],q[(i+1)%4],p) for i in range(4))==total
               for p in product((r[0],r[2]),(r[1],r[3])))

def record(path,obj):
    path.write_bytes((json.dumps(obj,indent=2,sort_keys=True)+"\n").encode())

def capture(out, sample=False):
    cases=[]; native=[]; corrected=[]; oracle=[]
    for label,q in (("diamond",((0,-10),(10,0),(0,10),(-10,0))),
                    ("trapezoid",((0,0),(12,0),(9,12),(3,12))),
                    ("irregular",((-8,-9),(9,-4),(6,11),(-10,3)))):
        p=pm.Quad(q[0],q[1],q[3],q[2])
        assert p.is_convex
        for i,((x0,x1),(y0,y1)) in enumerate(product(combinations(range(-6,7,3),2),repeat=2)):
            r=(x0,y0,x1,y1); id=f"{label}-{i:03d}"
            cases.append(dict(id=id,quad=q,rect=r))
            native.append(dict(id=id,contained=pm.Rect(r) in p))
            corrected.append(dict(id=id,contained=pm.Rect(r).quad in p))
            oracle.append(dict(id=id,contained=expected(q,r)))
    if sample:
        ids = {"diamond-000","diamond-004","diamond-006","diamond-008",
               "trapezoid-000","trapezoid-077","trapezoid-078","trapezoid-097",
               "irregular-000","irregular-003","irregular-006","irregular-044"}
        cases,native,corrected,oracle = ([row for row in rows if row["id"] in ids]
                                        for rows in (cases,native,corrected,oracle))
    out.mkdir(parents=True,exist_ok=True)
    record(out/"plan.json",dict(schema="rect-quad-plan-v1",cases=cases))
    pin=sha256((out/"plan.json").read_bytes()).hexdigest()
    for label,rows in (("native",native),("native-four-corner",corrected),("oracle",oracle)):
        record(out/f"{label}.json",dict(schema="rect-quad-decisions-v1",plan_sha256=pin,decisions=rows))
    print(pm.VersionBind,pin,len(cases))

if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--sample",action="store_true")
    args=parser.parse_args()
    capture(args.output,args.sample)

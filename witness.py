"""Exact matched-size/displacement witness plus a provenance-pinned icon subpath."""
import json
from fractions import Fraction as F
from calibrate import compress, report, uniform
from pathsyntax import parse

def matched():
    s=parse("M1 0L9.0049 .0049L9 9.1054L1 9.1054ZM1.004 2L1.004 8L7.0054 8L7.0054 2Z")
    a=parse("M1 0L9 0L9 9.1L1 9.1ZM1.004 2L1.004 8L7 8L7 2Z")
    result={}
    for label, candidate in (("source",s),("uniform_2",uniform(s,2)),("local_manual",a)):
        sq=[(x-u)**2+(y-v)**2 for a,b in zip(s,candidate) for (x,y),(u,v) in zip(a,b)]
        result[label]=dict(report(s,candidate,F(".0071")),max_squared=str(max(sq)),
                           mean_squared=str(sum(sq)/len(sq)))
    return result

def shelter():
    # First of eight subpaths in OSMIC outdoor/shelter-14.svg, at commit
    # 94b418619c72fd2caa0edfa08c7a959ac3f48b2a (CC0).
    # The explicit repeated first vertex is removed; closepath preserves the edge.
    s=parse("M3.53125 0L2.53125 2L3 2L4.046875 0Z")
    return {name:report(s,points,F(".49")) for name,points in
            (("original",s),("uniform_0",uniform(s,0)),("uniform_1",uniform(s,1)),
             ("adaptive",compress(s,F(".49"))))}

if __name__=="__main__":
    print(json.dumps({"matched":matched(),"shelter_subpath":shelter()},sort_keys=True,indent=2))

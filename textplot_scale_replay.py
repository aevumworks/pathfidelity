"""Local native SymPy rescale with an exact finite binary-input reference."""
from fractions import Fraction
import json
import math

def replay():
    import sympy
    from sympy.plotting.textplot import rescale
    cases=[]
    for lo,hi in ((1e308,1.01e308),(-1.01e308,-1e308),(-1e308,1e308),(0.,1e308),(1e-320,2e-320),(0.,1.),(-10.,30.),(-1e-300,1e-300)):
        points=[lo,lo/2+hi/2,hi]
        exact=list(map(Fraction.from_float,points))
        for h in (5,9,17):
            expected=[round((x-exact[0])/(exact[-1]-exact[0])*(h-1)) for x in exact]
            result=rescale(points,len(points),h,lo,hi)
            cases.append({"range":[repr(lo),repr(hi)],"points":[repr(x) for x in points],"height":h,
                          "expected":expected,"observed":result,"match":result==expected})
    return {"sympy":sympy.__version__,"cases":cases}
if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,separators=(",",":")))

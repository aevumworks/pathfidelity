"""Compare exact conversion only; timing does not include publication."""
import json,random
from statistics import median
from time import perf_counter
from raw_bgra_convert import convert
from raw_bgra_replay import grid

def scalar(src):
    return bytes(x for r,g,b,a in zip(src[0::4],src[1::4],src[2::4],src[3::4])
                 for x in (b*a//255,g*a//255,r*a//255,a))

def bench():
    cases=[]
    for name,source in (("large_uniform_regions",b"".join(bytes((125,67,14,a))*250000 for a in (0,255,128,64))),("mixed_grid",grid()*15),("random_alpha",random.Random(17).randbytes(4*500000))):
        times=[[],[]]
        for rep in range(3):
            results={}
            for i in (0,1) if rep%2==0 else (1,0):
                start=perf_counter()
                results[i]=scalar(source) if i==0 else convert(source,len(source)//4,1,"floor")
                times[i].append(perf_counter()-start)
            assert results[0]==results[1]
        a,b=map(median,times)
        cases.append({"case":name,"pixels":len(source)//4,"same_output":True,
                      "scalar_seconds":a,"optimized_seconds":b,"ratio":a/b})
    return {"trials_per_case":3,"scope":"conversion only","cases":cases}
if __name__=="__main__":print(json.dumps(bench(),sort_keys=True))

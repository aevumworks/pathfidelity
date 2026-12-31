import json,itertools,hashlib,tempfile,subprocess,sys,copy
from pathlib import Path
from stackplot_receipt import capture,review,expected as expected_contract
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcdefaults()

def expected(values,masks):
    """Independent zero-baseline nonnegative stacked geometry at each x sample."""
    n=len(values[0]);result=[]
    for layer in range(len(values)):
        runs=[]; current=[]
        for x in range(n):
            valid=not any(masks[j][x] for j in range(layer+1))
            if not valid:
                if current:runs.append(current);current=[]
                continue
            lo=sum(values[j][x] for j in range(layer))
            current.append([x,lo,lo+values[layer][x]])
        if current:runs.append(current)
        result.append(runs)
    return result

def observed(polys):
    result=[]
    for poly in polys:
        paths=[]
        for path in poly.get_paths():
            byx={}
            for x,y in path.vertices:
                if not np.isfinite(x) or not np.isfinite(y):raise ValueError("nonfinite path")
                byx.setdefault(float(x),[]).append(float(y))
            paths.append([[x,min(ys),max(ys)] for x,ys in sorted(byx.items())])
        result.append(paths)
    return result

def run():
    rows=[];n=9
    patterns=[(),(0,),(4,),(8,),(3,4,5),(0,2,4,6,8),(1,3,5,7),tuple(range(n))]
    for layer,pattern,dtype in itertools.product(range(3),patterns,("int64","float64")):
        values=[[1+j+x%3 for x in range(n)] for j in range(3)]
        masks=[[j==layer and x in pattern for x in range(n)] for j in range(3)]
        for j in range(3):
            for x in range(n):
                if masks[j][x]:values[j][x]=1000+x
        plan=[[None if m else v for v,m in zip(row,mask)] for row,mask in zip(values,masks)]
        exp=expected(values,masks)
        assert exp==expected_contract(plan)
        for mode in ("masked","explicit_nan"):
            arrays=[np.ma.array(v,mask=m,dtype=dtype) for v,m in zip(values,masks)]
            if mode=="explicit_nan":arrays=[a.astype(float).filled(np.nan) for a in arrays]
            f,ax=plt.subplots()
            try:
                polys=ax.stackplot(np.arange(n),*arrays,baseline="zero")
                got=observed(polys)
                assert got==capture(polys)
                assert review(plan,got)["matched"]==(got==exp)
                rows.append({"layer":layer,"pattern":list(pattern),"dtype":dtype,"mode":mode,"matches":got==exp,
                    "bad_layers":[i for i,(a,b) in enumerate(zip(exp,got)) if a!=b],
                    "ymax":round(float(ax.get_ylim()[1]),6)})
            finally:plt.close(f)
    return {"matplotlib":matplotlib.__version__,"numpy":np.__version__,"rows":rows,"cli_controls":cli_controls()}

def cli_controls():
    plan=[[1,2,None,4,5,6],[2]*6,[1]*6]
    masked=np.ma.array([1,2,999,4,5,6],mask=[0,0,1,0,0,0])
    native={}
    for name,data in (("masked",masked),("correct",masked.astype(float).filled(np.nan))):
        f,ax=plt.subplots()
        try:native[name]=capture(ax.stackplot(np.arange(6),data,[2]*6,[1]*6))
        finally:plt.close(f)
    good=native["correct"]
    wrong=copy.deepcopy(good);wrong[0][0][0][2]=999
    bridge=copy.deepcopy(good);bridge[0]=[bridge[0][0]+bridge[0][1]]
    cases=[("correct",good,0),("masked",native["masked"],1),("missing_layer",good[:-1],1),
           ("changed_bound",wrong,1),("bridged_gap",bridge,1),("wrong_pin",good,2)]
    results=[]
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);approved=d/"approved.json";approved.write_text(json.dumps(plan),encoding="utf-8")
        pin=hashlib.sha256(approved.read_bytes()).hexdigest()
        for name,geometry,code in cases:
            p=d/(name+".json");p.write_text(json.dumps(geometry),encoding="utf-8")
            before=hashlib.sha256(p.read_bytes()).hexdigest()
            r=subprocess.run([sys.executable,str(Path(__file__).with_name("stackplot_receipt.py")),str(approved),str(p),
                "--require-approved-sha256","0"*64 if name=="wrong_pin" else pin],capture_output=True,timeout=5)
            assert r.returncode==code,(name,r.stdout,r.stderr)
            assert before==hashlib.sha256(p.read_bytes()).hexdigest()
            results.append({"case":name,"exit":r.returncode,"report":json.loads(r.stdout)})
        assert hashlib.sha256(approved.read_bytes()).hexdigest()==pin
    return results
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))

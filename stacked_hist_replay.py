import itertools,json,hashlib,copy,tempfile,subprocess,sys
from pathlib import Path
from stacked_hist_receipt import capture as capture_receipt,expected as expected_receipt,review
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcdefaults()

def expected(edges,groups,weights,bottom):
    bins=len(edges)-1
    total=[0]*bins;counts=[];rects=[]
    for group,weight in zip(groups,weights):
        hist=[sum(w for x,w in zip(group,weight) if l<=x and (x<r or (i==bins-1 and x==r)))
              for i,(l,r) in enumerate(zip(edges,edges[1:]))]
        rects.append([[edges[i],edges[i+1]-edges[i],bottom[i]+total[i],hist[i]] for i in range(bins)])
        total=[x+y for x,y in zip(total,hist)];counts.append(total[:])
    return counts,rects

def capture(containers,orientation):
    rows=[]
    for group in containers:
        out=[]
        for p in group:
            x,w,y,h=map(float,(p.get_x(),p.get_width(),p.get_y(),p.get_height()))
            out.append([x,w,y,h] if orientation=="vertical" else [y,h,x,w])
        rows.append(out)
    return rows

def run():
    rows=[];edges=[0,2,5,10,11]
    for groups_n,bottom,orientation,histtype,weighted in itertools.product((2,3),([0]*4,[3]*4,[-2]*4,[1,0,-2,4]),("vertical","horizontal"),("bar","barstacked"),(False,True)):
        groups=[[-1,0,1,2,2,5,11,12],[0,4,5,5,10,11],[-1,1,2,4,11]][:groups_n]
        weights=[[i%3 if weighted else 1 for i in range(len(g))] for g in groups]
        counts,rects=expected(edges,groups,weights,bottom)
        plan={"edges":edges,"groups":groups,"weights":weights,"bottom":bottom}
        assert expected_receipt(plan)=={"cumulative":counts,"rectangles":rects}
        f,ax=plt.subplots()
        try:
            n,e,p=ax.hist(groups,bins=edges,weights=weights if weighted else None,stacked=True,bottom=bottom,
                orientation=orientation,histtype=histtype,rwidth=1)
            got=capture(p,orientation)
            observation=capture_receipt(n,p,orientation)
            assert observation=={"cumulative":n.tolist(),"rectangles":got}
            assert review(plan,observation)["matched"]==(n.tolist()==counts and got==rects)
            rows.append({"groups":groups_n,"bottom":bottom,"orientation":orientation,"histtype":histtype,"weighted":weighted,"mode":"native",
                "counts_match":n.tolist()==counts,"geometry_match":got==rects,
                "bad_rectangles":sum(a!=b for u,v in zip(got,rects) for a,b in zip(u,v))})
        finally:plt.close(f)
        f,ax=plt.subplots()
        try:
            p=[]
            for rect in rects:
                x,w,y,h=map(list,zip(*rect))
                p.append(ax.bar(x,h,width=w,bottom=y,align="edge") if orientation=="vertical" else ax.barh(x,h,height=w,left=y,align="edge"))
            got=capture(p,orientation)
            rows.append({"groups":groups_n,"bottom":bottom,"orientation":orientation,"histtype":histtype,"weighted":weighted,"mode":"explicit-bars",
                "counts_match":None,"geometry_match":got==rects,
                "bad_rectangles":sum(a!=b for u,v in zip(got,rects) for a,b in zip(u,v))})
        finally:plt.close(f)
    return {"matplotlib":matplotlib.__version__,"numpy":np.__version__,"rows":rows,"cli_controls":cli_controls()}

def cli_controls():
    plan={"edges":[0,2,5,10,11],"groups":[[-1,0,1,2,2,5,11,12],[0,4,5,5,10,11]],"weights":[[1]*8,[1]*6],"bottom":[1,0,-2,4]}
    want=expected_receipt(plan)
    f,ax=plt.subplots()
    try:
        counts,edges,p=ax.hist(plan["groups"],bins=plan["edges"],weights=plan["weights"],stacked=True,bottom=plan["bottom"],rwidth=1)
        bad=capture_receipt(counts,p,"vertical")
    finally:plt.close(f)
    f,ax=plt.subplots()
    try:
        p=[]
        for rect in want["rectangles"]:
            x,w,y,h=map(list,zip(*rect))
            p.append(ax.bar(x,h,width=w,bottom=y,align="edge"))
        good=capture_receipt(counts,p,"vertical")
    finally:plt.close(f)
    bad_counts=copy.deepcopy(good);bad_counts["cumulative"][0][0]+=1
    bad_position=copy.deepcopy(good);bad_position["rectangles"][0][0][0]+=1
    missing=copy.deepcopy(good);missing["rectangles"].pop()
    results=[]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);approved=d/"approved.json";approved.write_text(json.dumps(plan),encoding="utf8")
        pin=hashlib.sha256(approved.read_bytes()).hexdigest()
        for name,obs,code in (("native",bad,1),("explicit_bars",good,0),("wrong_counts",bad_counts,1),("wrong_bin_position",bad_position,1),("missing_layer",missing,1),("wrong_pin",good,2)):
            path=d/(name+".json");path.write_text(json.dumps(obs),encoding="utf8")
            before=hashlib.sha256(path.read_bytes()).hexdigest()
            r=subprocess.run([sys.executable,str(Path(__file__).with_name("stacked_hist_receipt.py")),str(approved),str(path),
                "--require-approved-sha256","0"*64 if name=="wrong_pin" else pin],capture_output=True,timeout=5)
            assert r.returncode==code,(name,r.stdout,r.stderr)
            assert hashlib.sha256(path.read_bytes()).hexdigest()==before
            results.append({"case":name,"exit":r.returncode,"report":json.loads(r.stdout)})
        assert hashlib.sha256(approved.read_bytes()).hexdigest()==pin
    return results
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))

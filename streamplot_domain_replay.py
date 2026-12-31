import itertools,json,hashlib,tempfile,subprocess,sys,copy
from pathlib import Path
from streamplot_domain_receipt import capture,review
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as colors

rows=[];controls=None
for shape,pattern,norm_type,mode in itertools.product((6,11),("linear","quadratic"),("linear","log"),("native","partial_min","partial_max","explicit")):
 x=np.linspace(0,3,shape);y=np.linspace(0,4,shape);X,Y=np.meshgrid(x,y)
 C=2+X+2*Y if pattern=="linear" else 2+X**2+Y**2
 lo,hi=float(C.min()),float(C.max())
 norm=(colors.Normalize if norm_type=="linear" else colors.LogNorm)(**({"vmin":lo,"vmax":hi} if mode=="explicit" else {"vmin":lo} if mode=="partial_min" else {"vmax":hi} if mode=="partial_max" else {}))
 f,ax=plt.subplots()
 try:
  s=ax.streamplot(x,y,np.ones_like(X),np.full_like(Y,.3),color=C,cmap="viridis",norm=norm,density=.6)
  plan={"normalization":norm_type,"values_hex":[float(v).hex() for v in C.flat],
        "vmin_hex":lo.hex() if mode in ("partial_min","explicit") else None,
        "vmax_hex":hi.hex() if mode in ("partial_max","explicit") else None}
  observed=capture(s.lines.norm,[p.get_facecolor() for p in ax.patches])
  receipt=review(plan,observed)
  assert receipt["matched"]==([norm.vmin,norm.vmax]==[lo,hi])
  rows.append({"shape":shape,"pattern":pattern,"norm":norm_type,"mode":mode,"receipt":receipt})
  if shape==6 and pattern=="linear" and norm_type=="linear" and mode=="native":controls=[plan,observed]
  if shape==6 and pattern=="linear" and norm_type=="linear" and mode=="explicit":controls.append(observed)
 finally:plt.close(f)
def cli_controls():
 plan,bad,good=controls
 wrong=copy.deepcopy(good);wrong["normalization"]="log"
 missing=copy.deepcopy(good);missing["vmax_hex"]=None
 results=[]
 with tempfile.TemporaryDirectory() as t:
  d=Path(t);p=d/"plan.json";p.write_text(json.dumps(plan),encoding="utf8");pin=hashlib.sha256(p.read_bytes()).hexdigest()
  for name,obs,code in (("native_collapsed",bad,1),("explicit_correct",good,0),("wrong_norm",wrong,1),("unavailable_bound",missing,1),("wrong_pin",good,2)):
   q=d/(name+".json");q.write_text(json.dumps(obs),encoding="utf8")
   before=hashlib.sha256(q.read_bytes()).hexdigest()
   r=subprocess.run([sys.executable,str(Path(__file__).with_name("streamplot_domain_receipt.py")),str(p),str(q),"--require-approved-sha256","0"*64 if name=="wrong_pin" else pin],capture_output=True,timeout=8)
   assert r.returncode==code,(name,r.stdout,r.stderr)
   assert hashlib.sha256(q.read_bytes()).hexdigest()==before
   results.append({"case":name,"exit":code,"report":json.loads(r.stdout)})
  assert hashlib.sha256(p.read_bytes()).hexdigest()==pin
 return results
print(json.dumps({"matplotlib":matplotlib.__version__,"numpy":np.__version__,"rows":rows,"cli_controls":cli_controls()},sort_keys=True,indent=2))

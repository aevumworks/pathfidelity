"""Actual PNG writer/reader controls, including a quantization admission refusal."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import numpy as np
from PIL import Image
from tvl1_reference import solve

CMD=[sys.executable,"-B",str(Path(__file__).with_name("tvl1_png_delivery.py"))]

def prepare(root,frames,threshold):
    root.mkdir()
    files=[]
    for i,f in enumerate(frames):
        path=root/f"frame-{i}.png"
        Image.fromarray(f).save(path)
        files.append({"name":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    plan=root/"approved.json"
    plan.write_text(json.dumps({"frames":files,"weight":1,"max_gap_per_pixel":threshold}),encoding="utf-8")
    return plan

def run(mode,plan,out,expected,iterations=700,pin=None):
    before=hashlib.sha256(plan.read_bytes()).hexdigest()
    result=subprocess.run(CMD+[mode,str(plan),str(out),"--plan-sha256",pin or before,
                               "--iterations",str(iterations)],capture_output=True,text=True,timeout=30)
    if result.returncode!=expected:
        raise RuntimeError(f"{mode} expected {expected}, got {result.returncode}: {result.stderr}")
    if before!=hashlib.sha256(plan.read_bytes()).hexdigest():
        raise RuntimeError("approved plan modified")
    return json.loads(result.stdout) if expected!=2 else {}

def replay():
    cases=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        const=np.full((5,8,8),128,dtype=np.uint8);const[0]=0
        plan=prepare(root/"constant",const,1e-8);out=root/"good"
        original={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in plan.parent.iterdir()}
        a=run("produce",plan,out,0)
        if run("verify",plan,out,0)!=a:raise RuntimeError("readback report mismatch")
        cases.append({"case":"constant","exit":0,"gap_per_pixel":round(a["gap_per_pixel"],10)})
        before={p.name:p.read_bytes() for p in out.iterdir()}
        run("produce",plan,out,2)
        if before!={p.name:p.read_bytes() for p in out.iterdir()}:raise RuntimeError("clobbered output")
        cases.append({"case":"existing_output","exit":2})
        changed=root/"changed";shutil.copytree(out,changed)
        with Image.open(changed/"result.png") as im:pixels=np.array(im)
        pixels[0,0]=0;Image.fromarray(pixels).save(changed/"result.png")
        b=run("verify",plan,changed,1)
        cases.append({"case":"changed_pixel","exit":1,"gap_per_pixel":round(b["gap_per_pixel"],10)})
        bad=root/"infeasible";shutil.copytree(out,bad)
        z=np.frombuffer((bad/"dual.bin").read_bytes(),dtype="<f8").copy();z[-1]=2
        (bad/"dual.bin").write_bytes(z.astype("<f8").tobytes())
        run("verify",plan,bad,2);cases.append({"case":"infeasible_dual","exit":2})
        run("verify",plan,out,2,pin="0"*64);cases.append({"case":"wrong_plan_pin","exit":2})
        if original!={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in plan.parent.iterdir()}:
            raise RuntimeError("source changed")
        random=np.random.default_rng(1).integers(0,256,(3,8,8),dtype=np.uint8)
        _,float_report=solve(random,iterations=700)
        float_gap=float_report["gap"]/64
        strict=prepare(root/"strict",random,.0001)
        if not float_gap<.0001:raise RuntimeError("fixture float gap")
        target=root/"strict_result"
        c=run("produce",strict,target,1)
        if target.exists():raise RuntimeError("rejected output published")
        cases.append({"case":"quantized_gap_refusal","exit":1,
                      "float_gap_per_pixel":round(float_gap,10),
                      "decoded_gap_per_pixel":round(c["gap_per_pixel"],10)})
        loose=prepare(root/"loose",random,.0003);target=root/"loose_result"
        d=run("produce",loose,target,0)
        if run("verify",loose,target,0)!=d:raise RuntimeError("loose readback")
        cases.append({"case":"quantized_gap_accepted","exit":0,"gap_per_pixel":round(d["gap_per_pixel"],10)})
    return {"numpy":np.__version__,"pillow":Image.__version__,"cases":cases}

if __name__=="__main__":
    print(json.dumps(replay(),sort_keys=True,separators=(",",":")))

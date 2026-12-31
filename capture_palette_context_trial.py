"""Run real capture and independent review CLI verdicts on both renderers."""
import json,subprocess,sys,tempfile
from pathlib import Path
from palette_context_receipt import read,sha
ROOT=Path(__file__).resolve().parent
D=ROOT/"examples/palette-context"
PIN="7b2c9ea6204e21930e384b3ac3e00de2c0db178abf8cbe4fdc0b90631d363d63"

def trial():
    results={}
    with tempfile.TemporaryDirectory(prefix="调色 capture ") as tmp:
        tmp=Path(tmp)
        plan=tmp/"批准 计划.json"
        plan.write_bytes(read(D/"plan.json"))
        for name,expected in (("asset",0),("default",1),("preserve-ids",0),("flat-control",1)):
            asset=tmp/"候选 图.svg"
            asset.write_bytes(read(D/(name+".svg")))
            before=asset.read_bytes()
            for renderer in ("inkscape","resvg"):
                command=[sys.executable,"-B",str(ROOT/"capture_palette_context.py"),str(plan),str(asset),
                         "--renderer",renderer,"--observed-only","--require-plan-sha256",PIN]
                c=subprocess.run(command,capture_output=True)
                if c.returncode!=expected:raise ValueError(f"unexpected capture verdict: {name}/{renderer}/{c.returncode}")
                observed=tmp/"观察.json"
                observed.write_bytes(c.stdout)
                r=subprocess.run([sys.executable,"-S","-B",str(ROOT/"palette_context_receipt.py"),str(plan),str(asset),
                                  str(observed),"--require-plan-sha256",PIN],capture_output=True)
                if r.returncode!=expected:raise ValueError("independent receipt disagreement")
                if asset.read_bytes()!=before or sha(plan.read_bytes())!=PIN:raise ValueError("source changed")
                results[name+"/"+renderer]={"capture_exit":c.returncode,"receipt_exit":r.returncode,
                                            "receipt":json.loads(r.stdout)}
        both=subprocess.run([sys.executable,"-B",str(ROOT/"capture_palette_context.py"),str(plan),str(asset),
                             "--renderer","both","--require-plan-sha256",PIN],capture_output=True)
        if both.returncode!=1:raise ValueError("combined mismatched renderer verdict")
        combined=json.loads(both.stdout)
        results["both-flat-control"]={"capture_exit":both.returncode,
                                     "renderer_matches":{k:v["receipt"]["matched"] for k,v in combined["renderers"].items()}}
        asset.write_bytes(read(D/"asset.svg"))
        positive=subprocess.run([sys.executable,"-B",str(ROOT/"capture_palette_context.py"),str(plan),str(asset),
                                 "--renderer","both","--require-plan-sha256",PIN],capture_output=True)
        if positive.returncode!=0:raise ValueError("combined positive verdict")
        combined=json.loads(positive.stdout)
        results["both-asset"]={"capture_exit":positive.returncode,
                               "renderer_matches":{k:v["receipt"]["matched"] for k,v in combined["renderers"].items()}}
    return results
if __name__=="__main__":print(json.dumps(trial(),indent=2,sort_keys=True))

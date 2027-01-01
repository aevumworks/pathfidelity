"""Exercise actual local SVG visual-state gate on all four synthetic controls."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from svg_visual_state_gate import gate

def replay():
    fixtures=json.loads(Path("svg-css-captured.json").read_text())
    plan=[{"id":f"{w}-{hover}","width":w,"height":160,"target":"swatch","pointer":[40,40] if hover else [120,120],"sample":[50,40]}
          for w in (280,400) for hover in (False,True)]
    out=[]
    for case in fixtures:
        src=case["source"].encode()
        pin=hashlib.sha256(src).hexdigest()
        for k in ("minified","preserved"):
            r=gate(src,case[k].encode(),pin,plan)
            out.append({"id":case["id"],"variant":k,"receipt":r["receipt"],"approved":r["approved"],"observed":r["observed"]})
    return out
def cli_smoke():
    fixture=json.loads(Path("svg-css-captured.json").read_text())[0]
    with tempfile.TemporaryDirectory() as d:
        d=Path(d);source=d/"source.svg";out=d/"delivered.svg";p=d/"plan.json"
        source.write_text(fixture["source"],encoding="utf-8")
        p.write_text(json.dumps([{"id":"hover","width":280,"height":160,"target":"swatch","pointer":[40,40],"sample":[50,40]}]))
        before=source.read_bytes();pin=hashlib.sha256(before).hexdigest()
        for variant,expected in (("preserved",0),("minified",1)):
            out.write_text(fixture[variant],encoding="utf-8");raw=out.read_bytes()
            args=[sys.executable,"-B","svg_visual_state_gate.py",str(source),str(out),str(p),"--require-source-sha256",pin]
            process=subprocess.run(args,capture_output=True,timeout=30)
            assert process.returncode==expected,process.stderr
            assert json.loads(process.stdout)["receipt"]["matched"]==(expected==0)
            assert source.read_bytes()==before and out.read_bytes()==raw
        args[-1]="0"*64
        assert subprocess.run(args,capture_output=True,timeout=30).returncode==2
if __name__=="__main__":
    summary=replay();cli_smoke();print(json.dumps(summary,sort_keys=True,indent=2))

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT / "examples" / "rect-quad"
PIN = "8e827729f1eb87bf2e45487c8d886fa4829fadf002e0f7b74227061b871c4446"


class ReviewTest(unittest.TestCase):
    def test_actual_cli(self):
        plan=FIXTURE/"plan.json"
        native=json.loads((FIXTURE/"native.json").read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            def run(label, expected, modify=None, pin=PIN, raw=None):
                if modify is not None:
                    value=json.loads(json.dumps(native))
                    modify(value)
                    path=root/(label+".json")
                    path.write_text(json.dumps(value),encoding="utf-8")
                elif raw is not None:
                    path=root/(label+".json")
                    path.write_bytes(raw)
                else:
                    path=FIXTURE/(label+".json")
                r=subprocess.run([sys.executable,"-S","-B",str(ROOT/"rect_quad_review.py"),
                                  str(plan),pin,str(path)],capture_output=True,text=True,check=False)
                self.assertEqual(r.returncode,expected,(label,r.stdout,r.stderr))
                return json.loads(r.stdout)
            self.assertEqual(hashlib.sha256(plan.read_bytes()).hexdigest(),PIN)
            self.assertEqual(len(run("native",1)["mismatches"]),6)
            self.assertEqual(run("native-four-corner",0)["checked"],12)
            run("oracle",0)
            run("reorder",1,lambda x:x["decisions"].reverse())
            run("missing",2,lambda x:x["decisions"].pop())
            run("duplicate",2,lambda x:x["decisions"].append(x["decisions"][0]))
            run("unknown-id",2,lambda x:x["decisions"][0].update(id="other"))
            run("numeric",2,lambda x:x["decisions"][0].update(contained=1))
            run("stale",2,lambda x:x.update(plan_sha256="0"*64))
            run("unapproved",2,pin="0"*64,raw=json.dumps(native).encode())
            run("duplicate-key",2,raw=b'{"schema":"x","schema":"y"}')
            run("nonfinite",2,raw=b'{"schema": NaN}')

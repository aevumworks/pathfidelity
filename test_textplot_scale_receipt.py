import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from textplot_scale_receipt import positions,review
ROOT=Path(__file__).resolve().parent
class TextGridTest(unittest.TestCase):
    def test_extremes(self):
        for lo,hi in (("1e308","1.01e308"),("-1e308","1e308"),("1e-320","2e-320")):
            p={"range":[lo,hi],"points":[lo,hi],"height":9}
            self.assertEqual(positions(p),[0,8])
            self.assertFalse(review(p,[None,None])["match"])
    def test_ties(self):
        p={"range":["0","4"],"points":["0","1","2","3","4"],"height":3}
        self.assertEqual(positions(p),[0,0,1,2,2])
        for point in ("nan","inf","5"):
            with self.assertRaises(ValueError):positions({**p,"points":[point]})
        with self.assertRaises(ValueError):positions({**p,"range":["1","1"]})
    def test_native_captured(self):
        r=json.loads((ROOT/"textplot-scale-observed.json").read_text())
        self.assertEqual(len(r["cases"]),24)
        bad=0
        for x in r["cases"]:
            p={k:x[k] for k in ("range","points","height")}
            self.assertEqual(positions(p),x["expected"])
            receipt=review(p,x["observed"])
            self.assertEqual(receipt["match"],x["match"])
            bad+=not receipt["match"]
        self.assertEqual(bad,9)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"plan.json";o=Path(td)/"observed.json"
            p.write_text('{"range":["-1e308","1e308"],"points":["-1e308","0","1e308"],"height":5}')
            pin=hashlib.sha256(p.read_bytes()).hexdigest()
            cmd=[sys.executable,"-S","-B",str(ROOT/"textplot_scale_receipt.py"),str(p),"--require-plan-sha256",pin]
            r=subprocess.run(cmd,capture_output=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(json.loads(r.stdout),[0,2,4])
            for obs,code in (([0,2,4],0),([2,2,2],1),([0,2],2)):
                o.write_text(json.dumps(obs));self.assertEqual(subprocess.run(cmd+[str(o)],capture_output=True).returncode,code)
            self.assertEqual(subprocess.run(cmd[:-1]+["0"*64],capture_output=True).returncode,2)

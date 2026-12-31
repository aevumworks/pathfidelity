import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
from svg_aria_ax_receipt import review
ROOT=Path(__file__).resolve().parent
PLAN=ROOT/"examples/svg-aria-ax/approved.json"
OBS=ROOT/"svg-aria-ax-observed.json"
PIN="f02b0667c4ad396904f8d01d214db72c270169fddf6be6611fd9b39df8b99c0c"
class AXReceiptTest(unittest.TestCase):
    def test_native_observed(self):
        p=json.loads(PLAN.read_bytes());a=json.loads(OBS.read_bytes())
        self.assertEqual(hashlib.sha256(PLAN.read_bytes()).hexdigest(),PIN)
        self.assertEqual(a["browser"],"159.0.8154.58")
        self.assertEqual(len(a["rows"]),5)
        for k,v in a["rows"].items():
            r=review(p,v["observed"])
            self.assertEqual(r["match"],v["match"])
            self.assertEqual(r["different_fields"],["name"] if k=="default" else [])
    def test_control(self):
        p=json.loads(PLAN.read_bytes())
        self.assertEqual(review(p,{**p,"ignored":True,"description":None})["different_fields"],["ignored","description"])
        with self.assertRaises(ValueError):review(p,{"name":"Delivery Receipt"})
    def test_cli(self):
        cmd=[sys.executable,"-S","-B",str(ROOT/"svg_aria_ax_receipt.py"),str(PLAN),str(OBS),"--require-plan-sha256",PIN,"--variant"]
        for variant,code in (("fixture",0),("default",1),("unknown",2)):
            r=subprocess.run(cmd+[variant],capture_output=True)
            self.assertEqual(r.returncode,code,r.stderr)

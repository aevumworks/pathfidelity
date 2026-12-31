import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from circle_containment_receipt import review
ROOT=Path(__file__).resolve().parent
class CircleTest(unittest.TestCase):
    def test_exact_boundary(self):
        circle={"center":["0","0"],"radius":"1/10"}
        self.assertEqual(review([["1/10","0"],["1001/10000","0"]],circle)["outside_indices"],[1])
        self.assertTrue(review([["0","0"]],{"center":["0","0"],"radius":"0"})["match"])
    def test_native_captured_rational(self):
        r=json.loads((ROOT/"circle-containment-observed.json").read_text())
        self.assertEqual(len(r["cases"]),48)
        failures=[]
        for case in r["cases"]:
            x=review(case["points"],case["circle"])
            self.assertEqual(x,case["receipt"])
            if not x["match"]:failures.append(case["method"])
        self.assertEqual(failures,["raw"]*4)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"points.json";c=Path(td)/"circle.json"
            p.write_text(json.dumps([["0","0"],["1","0"]]),encoding="utf8");pin=hashlib.sha256(p.read_bytes()).hexdigest()
            for radius,code in (("1/2",0),("1/4",1)):
                c.write_text(json.dumps({"center":["1/2","0"],"radius":radius}),encoding="utf8")
                r=subprocess.run([sys.executable,"-S","-B",str(ROOT/"circle_containment_receipt.py"),str(p),str(c),"--require-points-sha256",pin],capture_output=True,timeout=5)
                self.assertEqual(r.returncode,code,r.stderr)

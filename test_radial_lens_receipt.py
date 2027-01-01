import unittest
from radial_lens_receipt import review,expected

def fixture():
    return {"fx":200,"fy":100,"cx":50,"cy":30,"k":["0.25",0,0],"atol":"0.0001",
            "points":[{"id":"center","xy":[50,30]},{"id":"edge","xy":[250,30]},{"id":"y","xy":[50,130]}]}


class LensTests(unittest.TestCase):
    def test_axes_and_center(self):
        p=fixture();a={"points":[{"id":"center","xy":[50,30]},{"id":"edge","xy":[300,30]},{"id":"y","xy":[50,155]}]}
        self.assertTrue(review(p,a)["matched"])
        a["points"][-1]["xy"]=[50,130]
        self.assertEqual(review(p,a)["different"],["y"])
        a["points"].pop()
        self.assertEqual(review(p,a)["missing"],["y"])
    def test_guard(self):
        p=fixture();p["fx"]=0
        with self.assertRaises(ValueError):expected(p)
        p=fixture();p["points"].append(p["points"][0])
        with self.assertRaises(ValueError):expected(p)

    def test_actual_demo(self):
        from try_radial_lens import trial
        self.assertTrue(trial()["demo_ok"])
    def test_cli(self):
        import hashlib,json,subprocess,sys,tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"p.json";a=Path(d)/"a.json";p.write_text(json.dumps(fixture()))
            a.write_text('{"points":[{"id":"center","xy":[50,30]},{"id":"edge","xy":[300,30]},{"id":"y","xy":[50,155]}]}')
            before=p.read_bytes(),a.read_bytes()
            args=[sys.executable,"-S","-B","radial_lens_receipt.py",str(p),str(a),"--plan-sha256"]
            for pin,code in [(hashlib.sha256(before[0]).hexdigest(),0),("0"*64,2)]:
                r=subprocess.run(args+[pin],capture_output=True,timeout=10)
                self.assertEqual(r.returncode,code,r.stderr)
            self.assertEqual(before,(p.read_bytes(),a.read_bytes()))

import hashlib,json,random,subprocess,sys,tempfile,unittest
from pathlib import Path
from constant_intensity_export import encode
from constant_intensity_receipt import review
ROOT=Path(__file__).resolve().parent
class ExportTests(unittest.TestCase):
    def test_reference_pngs(self):
        rng=random.Random(6110)
        for bits in (8,16):
            for _ in range(30):
                w,h=rng.randint(1,48),rng.randint(1,24);v=rng.randint(-10000,100000)
                raw,r=encode(w,h,bits,v);self.assertTrue(r['accepted']);self.assertEqual(r,review(raw,w,h,bits,v))
                self.assertEqual(r['observed_min'],max(0,min(v,(1<<bits)-1)))
                self.assertEqual(r['observed_min'],r['observed_max'])
                self.assertEqual(encode(w,h,bits,v)[0],raw)
    def test_new_file_cli(self):
        with tempfile.TemporaryDirectory(prefix='灰度 reference ') as td:
            p=Path(td);plan=p/'plan.json';out=p/'reference.png'
            raw=json.dumps(dict(width=5,height=3,bitdepth=16,value=70000)).encode();plan.write_bytes(raw)
            pin=hashlib.sha256(raw).hexdigest()
            cmd=[sys.executable,'-S','-B',str(ROOT/'constant_intensity_export.py'),str(plan),'--plan-sha256',pin,'--out',str(out)]
            r=subprocess.run(cmd,capture_output=True,timeout=10);self.assertEqual(r.returncode,0,r.stderr);before=out.read_bytes()
            report=json.loads(r.stdout);self.assertEqual(report['output_sha256'],hashlib.sha256(before).hexdigest());self.assertTrue(report['accepted'])
            self.assertEqual(subprocess.run(cmd,capture_output=True,timeout=10).returncode,2)
            bad=cmd.copy();bad[bad.index('--plan-sha256')+1]='0'*64;bad[-1]=str(p/'refused.png')
            self.assertEqual(subprocess.run(bad,capture_output=True,timeout=10).returncode,2)
            self.assertEqual((plan.read_bytes(),out.read_bytes()),(raw,before));self.assertEqual(set(p.iterdir()),{plan,out})
if __name__=='__main__':unittest.main()

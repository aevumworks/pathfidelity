import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from font_outline_receipt import review
SHA="1"*64
M=["moveTo",[[1,2]]];L=["lineTo",[[8,3]]];C=["curveTo",[[9,4],[9,5],[8,6]]];R=["lineTo",[[1,2]]];Z=["closePath",[]]
def font(path):
    return {"sha256":SHA,"upem":1000,"glyphs":[{"id":1,"outline":path}]}
class OutlineTests(unittest.TestCase):
    def test_closure(self):
        a=font([M,L,C,Z])
        self.assertTrue(review(a,font([M,L,C,R,Z]))["matched"])
        r=review(a,font([M,L,C,R]));self.assertFalse(r["matched"]);self.assertEqual(r["closure_only_mismatch"],1)
        r=review(a,font([M,L,C]));self.assertEqual(r["centerline_commands_matched"],0)
        r=review(a,font([M,L,Z]));self.assertEqual(r["centerline_commands_matched"],0)
    def test_identity_and_unavailable(self):
        a=font([M,L,Z]);b=dict(a,sha256="0"*64)
        self.assertFalse(review(a,b)["matched"])
        b=dict(a,glyphs=[{"id":1,"error":"unavailable"}])
        self.assertEqual(review(a,b)["unavailable"],1)
        b=dict(a,glyphs=[{"id":2,"outline":[M,L,Z]}]);self.assertFalse(review(a,b)["matched"])
    def test_invalid(self):
        for bad in ([L,Z],[M,Z,L],[M,["lineTo",[[True,2]]],Z],[M,["quadTo",[[0,1],[2,3]]],Z]):
            with self.assertRaises(ValueError):review(font([M,L,Z]),font(bad))
        with self.assertRaises(ValueError):review(font([M,L]),font([M,L]))
    def test_cli_pinning(self):
        with tempfile.TemporaryDirectory() as folder:
            a=Path(folder)/"approved.json";b=Path(folder)/"observed.json"
            a.write_text(json.dumps(font([M,L,Z])));b.write_text(json.dumps(font([M,L,R,Z])))
            pin=hashlib.sha256(a.read_bytes()).hexdigest()
            def run(h):return subprocess.run([sys.executable,"-S","-B","font_outline_receipt.py",str(a),str(b),"--require-approved-sha256",h],capture_output=True).returncode
            self.assertEqual(run(pin),0)
            self.assertEqual(run("0"*64),2)
            b.write_text(json.dumps(font([M,L,R])));self.assertEqual(run(pin),1)
            b.write_text('{"sha256":"x","sha256":"y"}');self.assertEqual(run(pin),2)
if __name__=="__main__":unittest.main()

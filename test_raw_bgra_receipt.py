import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from raw_bgra_receipt import review
from raw_bgra_replay import grid
ROOT=Path(__file__).resolve().parent

class RawOverlayTest(unittest.TestCase):
    def test_all_channel_alpha_combinations(self):
        src=grid()
        for policy,offset in (("floor",0),("nearest",127)):
            output=bytes(x for r,g,b,a in zip(src[0::4],src[1::4],src[2::4],src[3::4]) for x in ((b*a+offset)//255,(g*a+offset)//255,(r*a+offset)//255,a))
            self.assertTrue(review(src,output,256,256,policy)["match"])
            opaque=bytearray(output);opaque[3::4]=b"\xff"*65536
            r=review(src,bytes(opaque),256,256,policy)
            self.assertEqual((r["alpha_mismatch_pixels"],r["rgb_mismatch_pixels"]),(65280,0))
    def test_native_observed_capture(self):
        r=json.loads((ROOT/"raw-bgra-observed.json").read_text())
        cases={(x["mode"],x["policy"]):x["receipt"] for x in r["cases"]}
        self.assertTrue(review(bytes.fromhex(r["sample"]["rgba"]),bytes.fromhex(r["sample"]["bgra"]),4,1,"floor")["match"])
        self.assertTrue(cases["Associate","floor"]["match"])
        self.assertEqual(cases["Associate","nearest"]["max_rgb_error"],1)
        self.assertEqual(cases["Associate","nearest"]["rgb_mismatch_pixels"],64078)
        self.assertEqual(cases["Set","floor"]["alpha_mismatch_pixels"],0)
        self.assertFalse(cases["Set","floor"]["match"])
        self.assertEqual(cases["deliberate_opaque_control","floor"]["alpha_mismatch_pixels"],65280)
    def test_cli_source_pin_and_separate_alpha(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);s=d/"source";o=d/"out";s.write_bytes(bytes((255,0,100,128)));pin=hashlib.sha256(s.read_bytes()).hexdigest()
            for data,code in [(bytes((50,0,128,128)),0),(bytes((50,0,128,255)),1),(b"",2)]:
                o.write_bytes(data)
                r=subprocess.run([sys.executable,"-S","-B",str(ROOT/"raw_bgra_receipt.py"),str(s),str(o),"--width","1","--height","1","--rounding","floor","--require-source-sha256",pin],capture_output=True,timeout=5)
                self.assertEqual(r.returncode,code,r.stderr);self.assertEqual(o.read_bytes(),data)

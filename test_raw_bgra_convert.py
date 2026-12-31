import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from raw_bgra_convert import convert,publish
from raw_bgra_receipt import review
from raw_bgra_replay import grid
ROOT=Path(__file__).resolve().parent

def scalar(source,policy):
    offset=127 if policy=="nearest" else 0
    return bytes(x for r,g,b,a in zip(source[0::4],source[1::4],source[2::4],source[3::4])
                 for x in ((b*a+offset)//255,(g*a+offset)//255,(r*a+offset)//255,a))

class ConvertTests(unittest.TestCase):
    def test_grid_and_block_boundaries(self):
        src=grid()
        for policy in ("floor","nearest"):
            expected=scalar(src,policy)
            for size in (1,17,256,4096):
                self.assertEqual(convert(src,256,256,policy,block_pixels=size),expected)
            self.assertTrue(review(src,expected,256,256,policy)["match"])
    def test_actual_sample_and_mixed_alpha(self):
        capture=json.loads((ROOT/"raw-bgra-observed.json").read_text())
        s=bytes.fromhex(capture["sample"]["rgba"]);o=bytes.fromhex(capture["sample"]["bgra"])
        self.assertEqual(convert(s,4,1,"floor"),o)
        src=(s*4097)+bytes((17,99,19,255))*4096
        for policy in ("floor","nearest"):
            self.assertEqual(convert(src,len(src)//4,1,policy),scalar(src,policy))
    def test_pinned_publication_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);s=d/"source.rgba";o=d/"out.bgra"
            src=bytes((100,255,0,128));s.write_bytes(src);pin=hashlib.sha256(src).hexdigest()
            with self.assertRaises(ValueError):publish(s,o,1,1,"floor","0"*64)
            self.assertFalse(o.exists())
            report=publish(s,o,1,1,"floor",pin)
            self.assertTrue(report["match"]);self.assertEqual(o.read_bytes(),scalar(src,"floor"))
            prior=o.read_bytes()
            with self.assertRaises(FileExistsError):publish(s,o,1,1,"nearest",pin)
            self.assertEqual(o.read_bytes(),prior);self.assertEqual(s.read_bytes(),src)
            self.assertEqual({x.name for x in d.iterdir()},{"source.rgba","out.bgra"})

import hashlib,io,random,subprocess,sys,tempfile,unittest
from pathlib import Path
from solid_text_alpha_receipt import review
try:
    from PIL import Image
except ImportError:Image=None

class Planes(unittest.TestCase):
    def test_all_coverage_values(self):
        mask=bytes(range(256));rgb=(17,128,245)
        correct=b"".join(bytes(rgb+(a,)) for a in mask)
        altered=b"".join(bytes(tuple(c*a//255 for c in rgb)+(a,)) for a in mask)
        self.assertTrue(review(mask,correct,rgb)["matched"])
        r=review(mask,altered,rgb);self.assertEqual(r["alpha_mismatch_pixels"],0);self.assertEqual(r["edge_darkened_pixels"],254)
        self.assertEqual(review(mask,bytes([0])*1024,rgb)["alpha_mismatch_pixels"],255)
        with self.assertRaises(ValueError):review(bytes(256),correct,rgb)
    def test_invisible_pixel_not_claimed_wrong(self):
        self.assertTrue(review(b"\0\xff",b"\x99\x88\x77\0\xff\0\0\xff",[255,0,0])["matched"])

@unittest.skipIf(Image is None,"optional Pillow native")
class Files(unittest.TestCase):
    def test_real_png_export_and_no_replace(self):
        from solid_text_alpha_export import make_png,deliver
        from solid_text_alpha_receipt import verify
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"mask.png");out=Path(d,"output.png")
            mask=Image.frombytes("L",(16,16),bytes(range(256)));mask.save(p)
            data=p.read_bytes();pin=hashlib.sha256(data).hexdigest();rgba,r=make_png(data,[10,180,240],pin)
            self.assertTrue(r["matched"]);deliver(rgba,out);self.assertTrue(verify(data,out.read_bytes(),[10,180,240],pin)["matched"])
            with self.assertRaises(FileExistsError):deliver(b"replacement",out)
            self.assertEqual(out.read_bytes(),rgba);self.assertEqual(p.read_bytes(),data)
            with self.assertRaises(ValueError):make_png(data,[10,180,240],"0"*64)
            self.assertEqual(sorted(x.name for x in Path(d).iterdir()),["mask.png","output.png"])
    def test_captured_native_sample(self):
        from solid_text_alpha_receipt import verify
        root=Path(__file__).with_name("examples")/"solid-text-alpha"
        raw=(root/"coverage.png").read_bytes();pin="f8ec37187cb08737d81ccb249ccb6a29ea0616f4684fa8f8a3b74c61ecd0e9af"
        self.assertEqual(hashlib.sha256(raw).hexdigest(),pin)
        bad=verify(raw,(root/"native.png").read_bytes(),[35,150,240],pin)
        good=verify(raw,(root/"corrected.png").read_bytes(),[35,150,240],pin)
        self.assertEqual(bad["edge_darkened_pixels"],555);self.assertEqual(bad["alpha_mismatch_pixels"],0);self.assertTrue(good["matched"])
if __name__=="__main__":unittest.main()

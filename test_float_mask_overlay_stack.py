import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import unittest
from float_mask_overlay_stack import review
try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None


class StackTests(unittest.TestCase):
    def test_seeded_oracle(self):
        rng = random.Random(552)
        for _ in range(160):
            n = rng.randrange(1,81)
            src = struct.pack(f"={n}f", *[rng.choice([-0.0, 0.0, 1.5, -9.2]) for _ in range(n)])
            layers = [(bytes(rng.choice([0,255]) for _ in range(n)), rng.choice([-0.0,0.0,-2.5,7.25]))
                      for _ in range(rng.randrange(1,7))]
            expected = bytearray(src)
            for mask, value in layers:
                for j, b in enumerate(mask):
                    if b:
                        expected[j*4:j*4+4] = struct.pack("=f",value)
            good = review(src, layers, expected)
            self.assertTrue(good["matched"])
            self.assertEqual(sum(good["pixels_by_final_owner"]),n)
            j = rng.randrange(n)
            expected[4*j] ^= 1
            self.assertEqual(sum(review(src,layers,expected)["mismatched_by_final_owner"]),1)

    def test_invalid(self):
        for mask in (b"\x01",b""):
            with self.assertRaises(ValueError):
                review(bytes(4),[(mask,3)],bytes(4))
        with self.assertRaises(ValueError):
            review(bytes(4),[(b"\xff",float("nan"))],bytes(4))

    @unittest.skipIf(Image is None,"optional Pillow")
    def test_real_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            size=(32,32)
            source=Image.new("F",size,0.25)
            source.putpixel((0,0),-0.0)
            a=root/"source.tif";source.save(a)
            masks=[]
            for i,xy in enumerate([[(2,2),(24,2),(24,24),(2,24)],
                                   [(8,1),(30,15),(8,30)],
                                   [(0,12),(31,12),(31,15),(0,15)]]):
                mask=Image.new("L",size);ImageDraw.Draw(mask).polygon(xy,fill=255)
                path=root/f"mask{i}.png";mask.save(path);masks.append((path,mask))
            dst=root/"dest.tif";inks=[-2.5,7.25,-0.0]
            def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
            before=sha(a)
            def invoke(code, order=(0,1,2), pin=before):
                args=[sys.executable,"-B","float_mask_overlay_stack.py",str(a),pin,str(dst)]
                for i in order:args += ["--layer",str(masks[i][0]),sha(masks[i][0]),str(inks[i])]
                p=subprocess.run(args,capture_output=True,text=True)
                self.assertEqual(p.returncode,code,p.stderr+p.stdout)
                return json.loads(p.stdout) if p.stdout else {}
            def render(order):
                im=source.copy()
                for i in order:im.paste(inks[i],(0,0,*size),masks[i][1])
                im.save(dst)
            render([0,1,2])
            good=invoke(0);self.assertEqual(sum(good["pixels_by_final_owner"]),1024)
            self.assertTrue(all(good["pixels_by_final_owner"]))
            invoke(2,pin="0"*64)
            invoke(1,order=(1,0,2))
            render([1,0,2]);self.assertGreater(sum(invoke(1)["mismatched_by_final_owner"]),0)
            render([0,2]);invoke(1)
            render([0,1,2]);im=Image.open(dst).copy();im.putpixel((0,0),0.0);im.save(dst)
            self.assertEqual(invoke(1)["mismatched_by_final_owner"][0],1)
            self.assertEqual(sha(a),before)


if __name__=="__main__":unittest.main()

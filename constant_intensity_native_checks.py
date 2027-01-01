import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from constant_intensity_receipt import saturate_constant
ROOT=Path(__file__).resolve().parent
class NativeChecks(unittest.TestCase):
    def test_actual_gray_png_cli(self):
        import numpy as np
        from PIL import Image
        from imageio.core import image_as_uint
        with tempfile.TemporaryDirectory(prefix='constant 灰度 ') as td:
            p=Path(td);source=p/'plan.json';out=p/'actual.png'
            for bits,value in ((8,300),(8,-5),(16,70000),(16,-5)):
                a=np.full((3,5),value,dtype=np.int32);src=a.tobytes()
                raw=json.dumps(dict(width=5,height=3,bitdepth=bits,value=value)).encode();source.write_bytes(raw)
                pin=hashlib.sha256(raw).hexdigest();cmd=[sys.executable,'-B',str(ROOT/'constant_intensity_receipt.py'),str(source),str(out),'--plan-sha256',pin]
                for producer,code in ((image_as_uint,1),(saturate_constant,0)):
                    Image.fromarray(producer(a,bits)).save(out,format='PNG');before=out.read_bytes()
                    r=subprocess.run(cmd,capture_output=True,timeout=15);self.assertEqual(r.returncode,code,r.stderr)
                    self.assertEqual(json.loads(r.stdout)['different_pixels'],15 if code else 0)
                    self.assertEqual((source.read_bytes(),out.read_bytes(),a.tobytes()),(raw,before,src))
                self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True,timeout=15).returncode,2)
    def test_reference_export_independent_decoder(self):
        import io,random
        from PIL import Image
        from constant_intensity_export import encode
        rng=random.Random(6110)
        for bits in (8,16):
            for _ in range(30):
                w,h=rng.randint(1,48),rng.randint(1,24);v=rng.randint(-10000,100000)
                raw,r=encode(w,h,bits,v)
                with Image.open(io.BytesIO(raw)) as im:
                    self.assertEqual(im.size,(w,h));self.assertEqual(im.getextrema(),(r['expected_level'],r['expected_level']))
    def test_saturation_rejects_nonconstant_and_nonfinite(self):
        import numpy as np
        for a in (np.array([[1,2]]),np.full((2,2),float('nan')),np.full((2,2),float('inf'))):
            with self.assertRaises(ValueError):saturate_constant(a,8)
if __name__=='__main__':unittest.main()

import io
import unittest
import numpy as np
from PIL import Image
from tvl1_png_delivery import png,produce,check

class TVL1PNGTests(unittest.TestCase):
    def test_readback_and_dual_boundary_shapes(self):
        for h,w in ((1,1),(1,7),(7,1),(4,4)):
            f=np.full((3,h,w),128,np.uint8);f[0]=0
            raw,dual,r=produce(f,1,1e-8,500)
            self.assertTrue(r["match"])
            self.assertEqual(check(f,1,1e-8,raw,dual),r)
            with self.assertRaises(ValueError):
                check(f,1,1e-8,raw,dual[:-1])

    def test_refuse_non_grayscale(self):
        out=io.BytesIO();Image.new("RGB",(2,2)).save(out,format="PNG")
        with self.assertRaises(ValueError):
            png(out.getvalue())

if __name__=="__main__":
    unittest.main()

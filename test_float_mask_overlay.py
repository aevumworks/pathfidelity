import struct,unittest
from float_mask_overlay import review
try:from PIL import Image
except ImportError:Image=None

class FloatMaskTests(unittest.TestCase):
    def test_binary32_and_unchanged_background(self):
        source=struct.pack("=4f",1.25,-0.0,-7.5,2.0);mask=bytes([0,0,255,255])
        expected=source[:8]+struct.pack("=2f",2.5,2.5)
        self.assertTrue(review(source,mask,expected,2.5)["matched"])
        changed=struct.pack("=4f",1.25,0.0,2.5,9.0)
        r=review(source,mask,changed,2.5);self.assertEqual((r["inside_mismatch"],r["outside_mismatch"]),(1,1))
        for bad in (bytes(4),bytes([0,0,5,255])):
            with self.assertRaises(ValueError):review(source,bad,expected,2.5)
    @unittest.skipIf(Image is None,"optional Pillow")
    def test_actual_adapter_and_tiff_delivery(self):
        import io,hashlib
        from float_mask_overlay import apply_mask,inspect
        def save(im,fmt):
            f=io.BytesIO();im.save(f,format=fmt);return f.getvalue()
        source=Image.frombytes("F",(2,2),struct.pack("=4f",1.25,-0.0,-7.5,2.0))
        mask=Image.frombytes("L",(2,2),bytes([0,0,255,255]));before=source.tobytes()
        fixed=apply_mask(source,mask,2.5);self.assertEqual(source.tobytes(),before)
        a=save(source,"TIFF");m=save(mask,"PNG");b=save(fixed,"TIFF");pins=[hashlib.sha256(x).hexdigest() for x in (a,m)]
        self.assertTrue(inspect(a,m,b,2.5,*pins)["matched"])
        with self.assertRaises(ValueError):inspect(a,m,b,2.5,"0"*64,pins[1])
if __name__=="__main__":unittest.main()

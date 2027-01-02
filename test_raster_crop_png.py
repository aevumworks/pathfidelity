import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
try:from PIL import Image
except ImportError:Image=None


@unittest.skipIf(Image is None,"optional Pillow")
class PNGTests(unittest.TestCase):
    def test_actual_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"源 source.png";dest=root/"new result.png";planpath=root/"plan.json"
            im=Image.new("RGB",(12,12))
            im.putdata([(19*x,19*y,(17*x+11*y)%256) for y in range(12) for x in range(12)])
            im.save(source)
            plan={"width":"4.7","height":"3.7","x":"1.7","y":"2.5","size_policy":"nearest-away","offset_policy":"nearest-away"}
            planpath.write_text(json.dumps(plan))
            pin=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            sourcepin=pin(source);planpin=pin(planpath)
            def invoke(mode,code,sp=sourcepin):
                r=subprocess.run([sys.executable,"-B","raster_crop_png.py",mode,str(planpath),planpin,str(source),sp,str(dest)],capture_output=True,text=True)
                self.assertEqual(r.returncode,code,r.stderr+r.stdout)
                return json.loads(r.stdout) if r.stdout else {}
            self.assertTrue(invoke("produce",0)["matched"])
            self.assertTrue(invoke("accept",0)["matched"])
            saved=pin(dest)
            invoke("produce",2);self.assertEqual(pin(dest),saved)
            invoke("accept",2,"0"*64)
            im.crop((1,2,6,6)).save(dest)
            self.assertEqual(invoke("accept",1)["mismatched_pixels"],20)
            self.assertEqual(pin(source),sourcepin)
            Image.new("RGBA",(12,12)).save(source)
            invoke("accept",2,pin(source))


    def test_declared_bit_depth_and_transparency(self):
        import struct,zlib,io
        from raster_crop_png import decode
        def chunk(tag,data):
            return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
        raw=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1,1,16,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"\x00\x11\x22\x33\x44\x55\x66"))+chunk(b"IEND",b"")
        with self.assertRaises(ValueError):decode(raw)
        f=io.BytesIO();Image.new("RGB",(1,1),(1,2,3)).save(f,format="PNG",transparency=(1,2,3))
        with self.assertRaises(ValueError):decode(f.getvalue())

if __name__=="__main__":unittest.main()

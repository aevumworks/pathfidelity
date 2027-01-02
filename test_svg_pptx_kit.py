import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from build_svg_pptx_kit import build,SVG_PIN,PPTX_PIN

class KitTest(unittest.TestCase):
    def test_isolated_receipt(self):
        root=Path(__file__).resolve().parent
        data=build(root)
        self.assertEqual(data,build(root))
        self.assertEqual(data,(root/"svg-pptx-kit.zip").read_bytes())
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)/"kit"
            with ZipFile(BytesIO(data)) as z:z.extractall(dest)
            pptx=dest/"mountain.pptx"
            self.assertEqual(hashlib.sha256(pptx.read_bytes()).hexdigest(),PPTX_PIN)
            for file,pin,code in (("mountain.svg",SVG_PIN,0),
               ("different-color.svg",hashlib.sha256((dest/"different-color.svg").read_bytes()).hexdigest(),1),
               ("different-color.svg",SVG_PIN,2)):
                r=subprocess.run([sys.executable,"-S","-B",str(dest/"verify.pyz"),str(dest/file),str(pptx),"--svg-sha256",pin],cwd=d,capture_output=True,text=True,timeout=15)
                self.assertEqual(r.returncode,code,r.stderr)
                if code in (0,1):
                    result=json.loads(r.stdout)
                    self.assertEqual(result["matched"],code==0)
                    self.assertEqual(len(result["shapes"]),5)
                    self.assertTrue(all(s["geometry"]["matched"] for s in result["shapes"]))
                    self.assertEqual([s["name"] for s in result["shapes"] if not s["explicit_fill_no_stroke"]],[] if code==0 else ["moon"])
            self.assertEqual(hashlib.sha256(pptx.read_bytes()).hexdigest(),PPTX_PIN)

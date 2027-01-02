import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
from pptx_polygon_receipt import review

XML='''<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree><p:sp><p:nvSpPr><p:cNvPr name="Polygon" id="7"/></p:nvSpPr><p:spPr><a:xfrm><a:off x="200" y="300"/><a:ext cx="40" cy="60"/></a:xfrm><a:custGeom><a:pathLst><a:path w="4" h="6"><a:moveTo><a:pt x="0" y="0"/></a:moveTo><a:lnTo><a:pt x="4" y="0"/></a:lnTo><a:lnTo><a:pt x="2" y="6"/></a:lnTo><a:close/></a:path></a:pathLst></a:custGeom></p:spPr></p:sp></p:spTree></p:cSld></p:sld>'''
PLAN={"slide":1,"name":"Polygon","vertices_emu":[[200,300],[240,300],[220,360]]}

class GeometryTest(unittest.TestCase):
    def test_actual_transform_and_failures(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"file.pptx"
            for body,want in [(XML,True),(XML.replace('cx="40"','cx="41"'),False),(XML.replace('x="200"','x="201"'),False)]:
                with ZipFile(f,"w") as z:z.writestr("ppt/slides/slide1.xml",body)
                self.assertEqual(review(f,PLAN)["matched"],want)
            for body in (XML.replace("<a:xfrm>","<a:xfrm rot=\"60000\">"),XML.replace("<a:close/>",""),XML.replace('name="Polygon"','name="Other"')):
                with ZipFile(f,"w") as z:z.writestr("ppt/slides/slide1.xml",body)
                with self.assertRaises(ValueError):review(f,PLAN)
    def test_cli_pins_and_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"plan.json";p.write_text(json.dumps(PLAN));f=p.with_suffix(".pptx")
            pin=hashlib.sha256(p.read_bytes()).hexdigest()
            args=[sys.executable,"-S","-B",str(Path(__file__).with_name("pptx_polygon_receipt.py")),str(p),str(f),"--plan-sha256",pin]
            for body,code in ((XML,0),(XML.replace('x="200"','x="201"'),1)):
                with ZipFile(f,"w") as z:z.writestr("ppt/slides/slide1.xml",body)
                self.assertEqual(subprocess.run(args,capture_output=True).returncode,code)
            self.assertEqual(subprocess.run(args[:-1]+["0"*64],capture_output=True).returncode,2)

import unittest
from pathlib import Path
from svg_pptx_polygon import source_plan

ROOT=Path(__file__).resolve().parent
def svg(viewbox,points,extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}"><polygon id="A" points="{points}" fill="#123abc" stroke="none" {extra}/></svg>'.encode()

class PlanTest(unittest.TestCase):
    def test_fixture(self):
        rows=source_plan((ROOT/"svg-pptx-demo/mountain.svg").read_bytes())
        self.assertEqual([r["shape"]["name"] for r in rows],["sky","moon","far","peak","foreground"])
        self.assertEqual(rows[0]["shape"]["vertices_emu"],[[0,0],[12192000,0],[12192000,6858000],[0,6858000]])
        self.assertEqual(rows[1]["shape"]["vertices_emu"][0],[8763000,914400])
    def test_centered_fractional(self):
        rows=source_plan(svg("0 0 100 100","0,0 100,0 50.5,100"))
        self.assertEqual(rows[0]["shape"]["vertices_emu"],[[2667000,0],[9525000,0],[6130290,6858000]])
        self.assertEqual(rows[0]["rgb"],"123ABC")
    def test_reject_unsupported(self):
        for raw in (svg("0 0 100 100","0,0 100,0 50.00001,100"),
                    svg("0 0 100 100","0,0 101,0 50,100"),
                    svg("0 0 100 100","0,0 100,0 50,100",'transform="translate(1)"'),
                    svg("0 0 100 100","0,0 100,0 50,100").replace(b'stroke="none"',b'stroke="#123456"')):
            with self.assertRaises(ValueError):source_plan(raw)
    def test_cli_published_file(self):
        import subprocess,sys,hashlib
        svg=ROOT/"svg-pptx-demo/mountain.svg";pptx=svg.with_suffix(".pptx")
        pin=hashlib.sha256(svg.read_bytes()).hexdigest()
        args=[sys.executable,"-S","-B",str(ROOT/"svg_pptx_polygon.py"),str(svg),str(pptx),"--svg-sha256",pin]
        self.assertEqual(subprocess.run(args,capture_output=True).returncode,0)
        self.assertEqual(subprocess.run(args[:-1]+["0"*64],capture_output=True).returncode,2)

import unittest,tempfile,json,subprocess,sys
from pathlib import Path
from rectangle_mask_plan import mask,png,main
class RectPlan(unittest.TestCase):
    def test_independent_pixels(self):
        for w,h in [(7,7),(11,10)]:
          for width in (1,2,3):
            box=[1,2,w-2,h-2];x0,y0,x1,y1=box
            expected=bytes(255 if x0<=x<=x1 and y0<=y<=y1 and min(x-x0,x1-x,y-y0,y1-y)<width else 0 for y in range(h) for x in range(w))
            self.assertEqual(mask([w,h],box,width),expected)
    def test_border(self):
        self.assertEqual(mask([3,3],[0,0,2,2],2),b"\xff"*9)
    def test_bad(self):
        for s,b,w in [([3,3],[0,0,3,2],1),([3,3],[0,0,2,2],0),([True,3],[0,0,2,2],1)]:
            with self.assertRaises(ValueError):mask(s,b,w)
    def test_png(self):
        b=png([2,2],b"\xff\0\0\xff")
        self.assertTrue(b.startswith(b"\x89PNG\r\n\x1a\n"));self.assertEqual(b,png([2,2],b"\xff\0\0\xff"))
    def test_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            plan=Path(t)/"plan.json";out=Path(t)/"mask.png"
            plan.write_text(json.dumps({"size":[3,3],"box":[0,0,2,2],"width":1}))
            cmd=[sys.executable,"-S","-B",str(Path(__file__).with_name("rectangle_mask_plan.py")),str(plan),str(out)]
            a=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(a.returncode,0)
            self.assertEqual(json.loads(a.stdout)["paint_pixels"],8);before=out.read_bytes()
            b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(b.returncode,2);self.assertEqual(before,out.read_bytes())
if __name__=="__main__":unittest.main()

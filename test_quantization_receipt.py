import json
from pathlib import Path
import unittest
from quantization_receipt import review,reassign_nearest
class QuantizationTests(unittest.TestCase):
    def test_capacity_and_error_independent(self):
        src=[(0,0,0),(255,255,255),(250,250,200)]
        out=[(0,0,0),(255,255,255),(0,0,0)]
        r=review(src,out,2)
        self.assertEqual(r["nonnearest_pixels"],1)
        self.assertEqual(r["nearest_used_palette_sse"],3075)
        self.assertFalse(r["capacity_sufficient"])
        fixed=reassign_nearest(iter(src),iter(out),2)
        self.assertEqual(fixed[-1],(255,255,255))
        self.assertEqual(review(src,fixed,2)["rgb_sse"],r["nearest_used_palette_sse"])
    def test_sufficient_capacity_can_lose_identity(self):
        r=review([(1,2,3),(1,2,4)],[(1,2,3),(1,2,3)],2)
        self.assertTrue(r["capacity_sufficient"])
        self.assertFalse(r["exact_pixels"])
        self.assertEqual(r["nonnearest_pixels"],0)
    def test_reject_invalid(self):
        for source,decoded,n in [([],[],1),([(0,0,0)],[(0,0,0),(0,0,0)],1),([(256,0,0)],[(0,0,0)],1),([(0,0,0)]*2,[(0,0,0),(1,1,1)],1)]:
            with self.assertRaises(ValueError):review(source,decoded,n)
    def test_native_archive(self):
        for tag,version in (("122","12.2.0"),("130","13.0.0")):
            data=json.loads((Path(__file__).parent/f"observed-quantization-{tag}.json").read_text())
            self.assertEqual(data["pillow"],version)
            self.assertEqual(len(data["rows"]),126)
            self.assertTrue(all(r["control_sse"]==r["nearest_used_palette_sse"] for r in data["rows"]))
            for route in ("default","median"):
                self.assertEqual(data["summary"][route]["nonnearest_pixels"],0)
                self.assertEqual(data["summary"][route]["sufficient_capacity_loss"],0)
            self.assertEqual(data["summary"]["octree"]["nonnearest_pixels"],850)
            self.assertEqual(data["summary"]["octree"]["sufficient_capacity_loss"],2)
            rim=[r for r in data["rows"] if r["sample"]=="gray-L" and r["requested"]==256 and r["route"]=="octree"][0]
            self.assertEqual(rim["output_colors"],16)

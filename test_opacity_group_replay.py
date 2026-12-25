from importlib.util import find_spec
import shutil
import unittest
from opacity_group_replay import CASES,render_all
from opacity_pixel_support import inspect


class OpacityGroupTests(unittest.TestCase):
    def test_exact_shared_raster_cell_witness(self):
        expected={"overlap":("400",400),"disjoint":None,"integer_touch":None,
                  "fractional_touch":("0",40),"fractional_gap":("0",40)}
        for name,rects in CASES.items():
            got=inspect(rects)["pairs"]
            self.assertEqual([(x["interior_overlap"],x["shared_unit_cells"]) for x in got],
                             [] if expected[name] is None else [expected[name]])
        self.assertEqual(inspect([["-1.5","0","-0.5","1"],["-0.4","0","0","1"]])["pairs"][0]["shared_unit_cells"],1)

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"requires Inkscape/Pillow")
    def test_actual_renderer_control(self):
        report=render_all()
        self.assertEqual({name:r["rgba_changed"] for name,r in report.items()},
                         {"overlap":400,"disjoint":0,"integer_touch":0,"fractional_touch":40,"fractional_gap":40})
        self.assertTrue(all(r["nonzero_alpha_mask_changed"]==0 for r in report.values()))
        self.assertEqual(report["fractional_gap"]["pairs"][0]["interior_overlap"],"0")

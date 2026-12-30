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

    def test_cached_footprints_against_independent_unit_cell_oracle(self):
        from fractions import Fraction
        from itertools import combinations
        from math import floor,ceil
        import random

        rng=random.Random(149)
        for n in (2,5,17,128):
            for _ in range(5):
                rectangles=[]
                exact=[]
                cells=[]
                for i in range(n):
                    x,y=rng.randrange(-32,32),rng.randrange(-32,32)
                    w,h=rng.randrange(1,20),rng.randrange(1,20)
                    r=tuple(Fraction(v,4) for v in (x,y,x+w,y+h))
                    exact.append(r)
                    rectangles.append([str(float(v)) for v in r])
                    cells.append({(a,b) for a in range(floor(r[0]),ceil(r[2]))
                                        for b in range(floor(r[1]),ceil(r[3]))})
                wanted=[]
                for i,j in combinations(range(n),2):
                    shared=len(cells[i]&cells[j])
                    if not shared:continue
                    a,b=exact[i],exact[j]
                    lo=max(a[0],b[0]);hi=min(a[2],b[2])
                    bottom=max(a[1],b[1]);top=min(a[3],b[3])
                    area=max(0,hi-lo)*max(0,top-bottom)
                    wanted.append({"rectangles":[i+1,j+1],"interior_overlap":str(area),
                                   "shared_unit_cells":shared})
                self.assertEqual(inspect(rectangles),{"possible_shared_pixel_support":bool(wanted),"pairs":wanted})

from fractions import Fraction as F
from importlib.util import find_spec
import shutil
import unittest

from pattern_map import remap
from pattern_transform_replay import PATH,replay


class PatternMapTests(unittest.TestCase):
    def test_exact_matrix_and_old_mapping_order(self):
        self.assertEqual(remap(PATH,["rotate(90 50 50)"],"translate(2 3)")["svg_pattern_transform"],
                         "matrix(0 1 -1 0 97 2)")
        self.assertEqual(remap(PATH,["translate(7 3)"])["svg_pattern_transform"],
                         "matrix(1 0 0 1 7 3)")
        r=remap(PATH,["matrix(1 0 1 1 0 0)"],"translate(2 3)")
        a,b,c,d,e,f=map(F,r["pattern_matrix"])
        for x,y in [(F(0),F(0)),(F(3),F(5)),(F(1,3),F(2,7))]:
            self.assertEqual((a*x+c*y+e,b*x+d*y+f),(x+2+y+3,y+3))
        with self.assertRaises(ValueError):
            remap(PATH,["scale(0)"])
        with self.assertRaises(ValueError):
            remap(PATH,[],"scale(0)")

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"requires Inkscape and Pillow")
    def test_native_mapping_and_equal_alpha_negative_control(self):
        rows=replay()
        self.assertEqual(len(rows),4)
        for r in rows:
            self.assertGreater(r["naive"]["rgba_changed"],2000)
            self.assertEqual(r["naive"]["alpha_changed"],0)
            self.assertEqual(r["mapped"],{"rgba_changed":0,"alpha_changed":0})
            self.assertEqual(r["solid"],r["mapped"])

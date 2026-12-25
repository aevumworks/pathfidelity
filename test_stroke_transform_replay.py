from importlib.util import find_spec
import shutil
import unittest

from affine_path import flatten
from pathsyntax import parse
from stroke_transform_replay import PATH, WIDTH, HEIGHT, fixture, render_all


def integer_outline(left, top, right, bottom, dx, dy):
    """Independent integer-pixel oracle for these rectangles only."""
    return {(x,y) for x in range(WIDTH) for y in range(HEIGHT)
            if left-dx <= x < right+dx and top-dy <= y < bottom+dy
            and not (left+dx <= x < right-dx and top+dy <= y < bottom-dy)}


class StrokeTransformTests(unittest.TestCase):
    def test_exact_centerline_and_independent_integer_oracle(self):
        flat = flatten(PATH, ["scale(2 1)"])["path"]
        self.assertEqual(parse(flat),parse("M40 20L120 20L120 60L40 60Z"))
        svg = fixture()
        for key in ("flat_4","flat_6","flat_8"):
            self.assertIn(f'd="{flat}"',svg[key])
        original = integer_outline(40,20,120,60,4,2)
        self.assertEqual(len(original),1280)
        self.assertEqual([len(original ^ integer_outline(40,20,120,60,w,w))
                          for w in (2,3,4)], [320,472,640])

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"Inkscape/Pillow optional")
    def test_real_raster_matches_integer_rectangle_oracle(self):
        actual=render_all()
        self.assertEqual(actual["nonuniform"],
                         {"horizontal_edge_width_px":4,"vertical_edge_width_px":8,"alpha_pixels_different":0})
        for w in (4,6,8):
            row=actual["flat_"+str(w)]
            self.assertEqual((row["horizontal_edge_width_px"],row["vertical_edge_width_px"]),(w,w))
            expected=len(integer_outline(40,20,120,60,4,2)^integer_outline(40,20,120,60,w//2,w//2))
            self.assertEqual(row["alpha_pixels_different"],expected)
        self.assertEqual(actual["outline"],actual["nonuniform"])
        self.assertEqual(actual["uniform_flat_8"],actual["uniform"])

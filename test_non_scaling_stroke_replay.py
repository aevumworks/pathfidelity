from importlib.util import find_spec
import shutil
import unittest

from non_scaling_stroke_replay import replay
from stroke_transform_replay import PATH
from stroke_width_witness import witness


class NonScalingStrokeTest(unittest.TestCase):
    def test_explicit_resolved_vector_effect(self):
        for transform in ("scale(2 1)","matrix(1 0 1 1 0 0)","scale(-2 2)"):
            ordinary=witness(PATH,[transform])
            fixed=witness(PATH,[transform],vector_effect="non-scaling-stroke")
            self.assertEqual(ordinary["flattened_path"],fixed["flattened_path"])
            self.assertTrue(fixed["single_mid_edge_width_possible"])
            self.assertEqual(fixed["scale_squared"],"1")
            self.assertTrue(fixed["preserve_vector_effect"])
            self.assertTrue(all(row["width_scale_squared"]=="1" for row in fixed["edges"]))
        with self.assertRaises(ValueError):witness(PATH,["scale(1)"],vector_effect="unknown")

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"Inkscape/Pillow optional")
    def test_actual_responsive_viewport_raster(self):
        rows={(r["viewport_scale"],r["variant"]):r for r in replay()["rows"]}
        for scale in (1,2):
            for variant in ("source","preserved"):
                row=rows[scale,variant]
                self.assertEqual((row["vertical_width_px"],row["horizontal_width_px"],
                                  row["different_rgba_pixels"]),(4,4,0))
        self.assertEqual(rows[1,"dropped"]["different_rgba_pixels"],0)
        self.assertEqual(rows[2,"dropped"]["different_rgba_pixels"],1920)
        self.assertEqual((rows[2,"dropped"]["vertical_width_px"],rows[2,"dropped"]["horizontal_width_px"]),(8,8))
        self.assertGreater(rows[1,"ordinary_source"]["different_rgba_pixels"],0)

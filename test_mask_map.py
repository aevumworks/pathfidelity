from importlib.util import find_spec
import shutil
import unittest

from mask_map import remap
from mask_transform_replay import PATH, REGION, replay


class MaskMapTests(unittest.TestCase):
    def test_region_mapping_and_refusal(self):
        result=remap(PATH,["rotate(90 50 50)"],("10","20","70","60"))
        self.assertEqual(result["mask_region"],{"x":"20","y":"10","width":"60","height":"70"})
        self.assertEqual(result["mask_content_group_transform"],"matrix(0 1 -1 0 100 0)")
        for transform in ("matrix(1 0 1 1 0 0)","matrix(1 1 0 1 0 0)","scale(0)"):
            with self.assertRaises(ValueError):
                remap(PATH,[transform],REGION)
        for region in (("0","0","0","10"),("0","0","100%","10"),("0","0","10","-10")):
            with self.assertRaises(ValueError):
                remap(PATH,[],region)

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"requires Inkscape and Pillow")
    def test_native_mask_and_solid_control(self):
        rows=replay()
        self.assertEqual(len(rows),4)
        for row in rows:
            self.assertGreater(row["naive"]["alpha_changed"],0)
            self.assertEqual(row["mapped"],{"rgba_changed":0,"alpha_changed":0})
            self.assertEqual(row["solid"],row["mapped"])

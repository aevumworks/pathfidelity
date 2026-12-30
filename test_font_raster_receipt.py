import copy,unittest
from font_raster_receipt import review

class RasterTests(unittest.TestCase):
    def test_equal_advance_not_equal_mask(self):
        plan=dict(renderer=dict(pillow="a",freetype="b",harfbuzz="c",raqm="d"),size_px=32,
                  runs=[dict(text="A",advance_64=1024,size=[12,20],offset=[0,3],mask_sha256="a"*64)])
        self.assertTrue(review(plan,plan)["matches"])
        changed=copy.deepcopy(plan);changed["runs"][0]["mask_sha256"]="b"*64
        r=review(plan,changed);self.assertTrue(r["advances_match"]);self.assertFalse(r["matches"])
        changed=copy.deepcopy(plan);changed["renderer"]["pillow"]="different"
        self.assertFalse(review(plan,changed)["profile_matches"])
        changed=copy.deepcopy(plan);changed["runs"]*=2
        with self.assertRaises(ValueError):review(plan,changed)

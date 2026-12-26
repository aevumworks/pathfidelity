from importlib.util import find_spec
import shutil
import unittest
from offset_filter_map import remap, geometric_candidate
from offset_filter_replay import PATH, REGION, OFFSET, replay


class OffsetFilterMapTests(unittest.TestCase):
    def test_map_vector_separately_from_region_and_refuse_unverified(self):
        t=remap(PATH,["translate(15 6)"],REGION,OFFSET)
        self.assertEqual(t["filter_region"],{"x":"30","y":"21","width":"65","height":"60"})
        self.assertEqual(t["offset"],{"dx":"12","dy":"5"})
        s=remap(PATH,["scale(1.5 1.25)"],REGION,OFFSET)
        self.assertEqual(s["offset"],{"dx":"18","dy":"6.25"})
        self.assertEqual(s["filter_region"],{"x":"22.5","y":"18.75","width":"97.5","height":"75"})
        for t in ("rotate(90 50 50)","translate(120 0) scale(-1 1)","matrix(1 0 1 1 0 0)","scale(0)"):
            with self.assertRaises(ValueError):
                remap(PATH,[t],REGION,OFFSET)
        self.assertEqual(geometric_candidate(PATH,["rotate(90 50 50)"],REGION,OFFSET)["offset"],{"dx":"-5","dy":"12"})
        for offset in (("10%","2"),("nan","2"),("1",)):
            with self.assertRaises(ValueError):
                remap(PATH,[],REGION,offset)

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"requires Inkscape and Pillow")
    def test_native_positive_controls_and_disagreement_on_rotated_reflected_candidates(self):
        rows={row["case"]:row for row in replay()}
        for row in rows.values():
            self.assertEqual(row["solid"],{"rgba_changed":0,"alpha_changed":0})
            self.assertGreater(row["naive"]["rgba_changed"],0)
        for name in ("translation","axis_scale"):
            self.assertEqual(rows[name]["mapped"],rows[name]["solid"])
            self.assertGreater(rows[name]["offset_only"]["rgba_changed"],0)
        # The failures are observations of Inkscape 1.4, not a requirement
        # for future renderers to reproduce the same disagreement.
        import subprocess
        version=subprocess.check_output(["inkscape","--version"],text=True)
        if version.startswith("Inkscape 1.4 "):
            self.assertGreater(rows["quarter_turn"]["mapped"]["rgba_changed"],0)
            self.assertGreater(rows["reflection"]["mapped"]["rgba_changed"],0)

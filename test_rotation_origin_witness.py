from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import unittest

from rotation_origin_witness import resolve
from rotation_origin_replay import replay


class RotationOriginTests(unittest.TestCase):
    def test_explicit_box_resolves_percentage(self):
        self.assertEqual(resolve((20,20,40,20),(50,50),90)["transform"],"rotate(90 40 30)")
        self.assertEqual(resolve((0,0,100,100),(50,50),90)["transform"],"rotate(90 50 50)")
        self.assertEqual(resolve(("0.125","-7.5","1.25","12.5"),("12.5","-25"),"-7.125")["origin"],
                         ["0.28125","-10.625"])
        with self.assertRaises(ValueError):resolve((0,0,0,100),(50,50),90)

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"optional Inkscape/Pillow")
    def test_native_explicit_attribute_control(self):
        report=replay()
        rows={row["variant"]:row for row in report["rows"]}
        self.assertEqual(rows["unrotated"]["alpha_bounds"],[20,20,60,40])
        self.assertIsNone(rows["origin_zero"]["alpha_bounds"])
        self.assertEqual(rows["fill_box_attribute"]["alpha_bounds"],[30,10,50,50])
        self.assertEqual(rows["view_box_attribute"]["alpha_bounds"],[60,20,80,60])
        # The CSS rendering observation is version-specific; do not assume a future
        # Inkscape has the same limitations.
        if report["renderer"].startswith("Inkscape 1.4 "):
            for name in ("fill_box_css","view_box_css"):
                self.assertEqual(rows[name]["alpha_bounds"],[20,20,60,40])
                self.assertGreater(rows[name]["different_from_attribute_pixels"],0)

    def test_recorded_hosted_chrome_rotation_origin(self):
        from replay_rotation_origin_browser import verify
        record=json.loads(Path(__file__).with_name("observed-rotation-origin.json").read_bytes())
        self.assertEqual(record["chrome"],"159.0.8154.58")
        verify(record)

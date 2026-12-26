import importlib.util
import shutil
import unittest

from clip_map import clip_mapping
from clip_transform_replay import CASES, CLIP, render


class ClipMapTest(unittest.TestCase):
    def test_exact_mapped_child(self):
        for key, (path, transform) in CASES.items():
            with self.subTest(key=key):
                result = clip_mapping(path, [transform], CLIP)
                self.assertIsNotNone(result["svg_clip_child_transform"])
                self.assertIsNotNone(result["flattened_clip_child"])
        result = clip_mapping(CASES["square"][0], [CASES["square"][1]], CLIP)
        self.assertEqual(result["clip_matrix"], ["0", "1", "-1", "0", "1", "0"])

    def test_nonfinite_matrix_and_invalid_child(self):
        r = clip_mapping("M20 20L60 20L60 100L20 100Z",
                         ["matrix(1 0 1 1 0 0)"], CLIP)
        self.assertEqual(r["clip_matrix"], ["1/3", "0", "2/3", "1", "0", "0"])
        self.assertIsNone(r["svg_clip_child_transform"])
        self.assertIsNone(r["flattened_clip_child"])
        with self.assertRaises(ValueError):
            clip_mapping(CASES["square"][0], [], "M0 0 C1 0 1 1 0 1Z")

    @unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),
                         "optional Inkscape/Pillow unavailable")
    def test_native_clip_render(self):
        result = render()
        for key, outcome in result.items():
            with self.subTest(key=key):
                self.assertGreater(outcome["flat"]["rgba_changed"], 0)
                self.assertEqual(outcome["child_transform"]["rgba_changed"], 0)
                self.assertEqual(outcome["baked_child"]["rgba_changed"], 0)
                self.assertEqual(outcome["solid_flat"]["rgba_changed"], 0)
                # Parent behavior is reported, not asserted across versions.

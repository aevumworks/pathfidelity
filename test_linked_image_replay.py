import importlib.util
import shutil
import unittest


@unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),
                     "native Inkscape and Pillow required")
class LinkedImageReplayTests(unittest.TestCase):
    def test_unchanged_document_does_not_guarantee_unchanged_pixels(self):
        from linked_image_replay import replay
        cases = replay()["cases"]
        a, m, s, e = (cases[name] for name in ("approved", "missing", "substituted", "embedded"))
        self.assertEqual(len({a["svg_sha256"], m["svg_sha256"], s["svg_sha256"]}), 1)
        self.assertEqual(a["resource_bytes"], s["resource_bytes"])
        self.assertNotEqual(a["resource_sha256"], s["resource_sha256"])
        self.assertTrue(a["resource_matches_independent_approved_bytes"])
        self.assertFalse(m["resource_matches_independent_approved_bytes"])
        self.assertFalse(s["resource_matches_independent_approved_bytes"])
        self.assertEqual([x["renderer_exit"] for x in (a,m,s,e)], [0,0,0,0])
        self.assertEqual([x["changed_rgba_pixels"] for x in (a,m,s,e)], [0,1024,1024,0])
        self.assertNotEqual(a["svg_sha256"], e["svg_sha256"])
        self.assertEqual(a["raster_sha256"], e["raster_sha256"])


if __name__ == "__main__":
    unittest.main()

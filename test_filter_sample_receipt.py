import importlib.util,shutil,unittest
from filter_sample_receipt import expected,review

class FilterSampleTests(unittest.TestCase):
    def test_white_and_thresholds(self):
        self.assertEqual(expected("#ffffff","1/2","sRGB"),[128,128,128,255])
        self.assertEqual(expected("#ffffff","1/2","linearRGB"),[188,188,188,255])
        self.assertEqual(expected("#204080","3/4","linearRGB"),[27,55,112,255])
        self.assertTrue(review("#ffffff","1/2","linearRGB",[187,187,187,255])["matched"])
        self.assertFalse(review("#ffffff","1/2","linearRGB",[128,128,128,255])["matched"])
        self.assertFalse(review("#ffffff","1/2","linearRGB",[188,188,188,254])["matched"])

    def test_monotone_and_invalid(self):
        for slope in ("1/2","3/4"):
            for mode in ("sRGB","linearRGB"):
                values=[expected("#%02x%02x%02x"%(i,i,i),slope,mode)[0] for i in range(256)]
                self.assertEqual(values,sorted(values))
                self.assertEqual(values[0],0)
        for x in (("red","1/2","sRGB"),("#000000","1/3","sRGB"),("#000000","1/2","default")):
            with self.assertRaises(ValueError):expected(*x)

@unittest.skipUnless(shutil.which("inkscape") and importlib.util.find_spec("PIL"),"native Inkscape/Pillow needed")
class NativeFilterSampleTests(unittest.TestCase):
    def test_actual_filter_mode_inheritance(self):
        from filter_sample_replay import run
        d=run()
        self.assertEqual(len(d["cases"]),40);self.assertEqual(len(d["pairs"]),8)
        for pair in d["pairs"]:
            self.assertTrue(all(pair[k] for k in ("default_equals_linear","srgb_override_equals_srgb","linear_override_equals_linear","mode_pixels_differ")))
        self.assertTrue(all(x["matched"] for x in d["cases"] if x["resolved_mode"]=="sRGB"))

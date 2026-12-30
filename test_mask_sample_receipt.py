import json
from pathlib import Path
import unittest
from mask_sample_receipt import expected_alpha, review

class MaskSampleTests(unittest.TestCase):
    def test_exact_grayscale_controls(self):
        for gray in range(256):
            self.assertEqual(expected_alpha(gray,"1","luminance"),gray)
            self.assertEqual(expected_alpha(gray,"1/2","luminance"),(gray+1)//2)
            self.assertEqual(expected_alpha(gray,"1","alpha"),255)
            self.assertEqual(expected_alpha(gray,"1/2","alpha"),128)
            for mode in ("alpha","luminance"):
                self.assertEqual(expected_alpha(gray,"0",mode),0)
        self.assertTrue(review(128,"1/2","luminance",63)["matched"])
        self.assertFalse(review(128,"1/2","alpha",64)["matched"])
        for gray,a,m in [(True,"1","alpha"),(256,"1","alpha"),(32,"auto","alpha"),(32,"1","match-source")]:
            with self.assertRaises(ValueError): expected_alpha(gray,a,m)
        with self.assertRaises(ValueError): review(0,"1","alpha",True)

    def test_recorded_native_cases(self):
        captured=json.loads(Path(__file__).with_name("mask-sample-observed.json").read_text())
        self.assertEqual(len(captured["cases"]),30)
        for c in captured["cases"]:
            result=review(c["gray"],c["opacity"],c["mode"],c["observed"])
            self.assertEqual(result,{k:c[k] for k in ("matched","expected","observed")})
        self.assertEqual(captured["matched"],22)

if __name__=="__main__":unittest.main()

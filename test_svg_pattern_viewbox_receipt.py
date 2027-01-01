import hashlib
import json
from pathlib import Path
import unittest
from svg_pattern_viewbox_receipt import review

class PatternTest(unittest.TestCase):
    def test_actual_optimizer_capture(self):
        rows=json.loads(Path(__file__).with_name("svgo-pattern-captured.json").read_text())
        removed=[]
        for row in rows:
            raw=row["source"].encode();pin=hashlib.sha256(raw).hexdigest()
            self.assertTrue(review(raw,raw,pin)["matched"])
            r=review(raw,row["remove"].encode(),pin)
            if any("viewBox" in c["attributes"] for c in r["changed"]):removed.append(row["id"])
        self.assertEqual(removed,["object-content","user-content","default-tile","transformed-tile"])
    def test_missing_or_unit_change(self):
        a=b'<svg xmlns="http://www.w3.org/2000/svg"><pattern id="p" viewBox="0 0 1 1" patternUnits="userSpaceOnUse"/></svg>'
        pin=hashlib.sha256(a).hexdigest()
        r=review(a,a.replace(b"userSpaceOnUse",b"objectBoundingBox"),pin)
        self.assertFalse(r["matched"])
        self.assertEqual(review(a,a.replace(b'id="p"',b'id="q"'),pin)["missing"],["p"])
        with self.assertRaises(ValueError):review(a,a,"0"*64)

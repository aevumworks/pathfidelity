import json
from pathlib import Path
import unittest
from svg_css_state_receipt import receipt
class StateTests(unittest.TestCase):
    def test_actual_captured_state_rosters(self):
        rows=json.loads(Path("svg-css-render-observed.json").read_text())
        def select(k):return [{"id":r["id"],"width":r["width"],"hovered":r["hovered"],**r["variants"][k]} for r in rows]
        a=select("source"); b=select("minified");c=select("preserved")
        self.assertEqual(len(a),16)
        result=receipt(a,b)
        self.assertEqual({(r["id"],r["width"],r["hovered"]) for r in result["differences"]},
            {("nested",280,True),("nested",400,True),("range",400,False),("range",400,True)})
        self.assertTrue(all(r["different_fields"]==["fill","pixel"] for r in result["differences"]))
        self.assertTrue(receipt(a,c)["matched"])
        self.assertFalse(receipt(a,c[:-1])["matched"])
        with self.assertRaises(ValueError):receipt(a,c+[c[0]])
    def test_pixel_sample_is_separate_from_style(self):
        a=[{"id":"x","width":280,"hovered":False,"fill":"red","pixel":[255,0,0]}]
        b=[{**a[0],"pixel":[0,0,255]}]
        self.assertEqual(receipt(a,b)["differences"][0]["different_fields"],["pixel"])

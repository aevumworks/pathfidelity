import json
from pathlib import Path
import unittest
from svg_aria_reference_receipt import review

SOURCE=b'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="a b" aria-describedby="c"><title id="a">Delivery</title><title id="b">Receipt</title><desc id="c">Two checks</desc></svg>'


class AriaReferenceTests(unittest.TestCase):
    def receipt(self,raw):
        return review(raw,"img",["Delivery","Receipt"],["Two checks"])

    def test_id_names_can_change(self):
        self.assertTrue(self.receipt(SOURCE)["matched"])
        self.assertTrue(self.receipt(SOURCE.replace(b'id="b"',b'id="next"').replace(b'a b',b'a next'))["matched"])

    def test_missing_role_and_reference_are_independent(self):
        r=self.receipt(SOURCE.replace(b' role="img"',b''))
        self.assertFalse(r["role_matches"])
        self.assertTrue(r["labels_match"])
        r=self.receipt(SOURCE.replace(b'id="a"',b'id="z"'))
        self.assertEqual(r["unresolved_labels"],1)
        self.assertFalse(r["labels_match"])
        self.assertTrue(r["descriptions_match"])

    def test_recorded_native_static_and_raster(self):
        report=json.loads(Path(__file__).with_name("svg-aria-reference-observed.json").read_bytes())
        self.assertFalse(report["browser_ax_observed"])
        rows=report["rows"]
        self.assertEqual([r["receipt"]["matched"] for r in rows],[True,False,False,False,True])
        self.assertEqual([r["receipt"]["role_matches"] for r in rows],[True,False,False,False,True])
        self.assertEqual([r["receipt"]["unresolved_labels"] for r in rows],[0,2,0,0,0])
        self.assertEqual([r["receipt"]["unresolved_descriptions"] for r in rows],[0,1,0,0,0])
        self.assertEqual(len({r["rgba_sha256"] for r in rows}),1)
        self.assertTrue(all(r["size"]==[32,24] for r in rows))

    def test_order_and_text(self):
        self.assertFalse(self.receipt(SOURCE.replace(b'a b',b'b a'))["matched"])
        self.assertFalse(self.receipt(SOURCE.replace(b'Two checks',b'One check'))["matched"])
        with self.assertRaises(ValueError):self.receipt(SOURCE.replace(b'id="c"',b'id="b"'))


if __name__=="__main__":
    unittest.main()

import hashlib
import json
from pathlib import Path
import unittest
from clipped_pick_receipt import expected,review

HERE=Path(__file__).resolve().parent
EX=HERE/"examples/clipped-pick"


class PickReceiptTests(unittest.TestCase):
    def test_negative_near(self):
        self.assertEqual(expected({"near":-2,"far":4,"planes":{"a":-3,"b":-1,"c":2,"d":5}}),["b","c"])

    def test_tie_and_boundary_rejected(self):
        for planes in ({"a":1,"b":2},{"a":2,"b":2}):
            with self.assertRaises(ValueError):
                expected({"near":1,"far":3,"planes":planes})

    def test_actual_versions(self):
        for tag in ("187","188"):
            data=json.loads((HERE/f"clipped-pick-{tag}-observed.json").read_bytes())
            for row in data["cases"]:
                plan={"near":row["near"],"far":row["far"],"planes":{f"plane-{j}":d for j,d in enumerate(row["depths"])}}
                self.assertEqual(expected(plan),row["corrected"])
                self.assertNotEqual(expected(plan),row["actual"])

    def test_example(self):
        raw=(EX/"plan.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),"df3377ecf4ca3d682ab469b6b114492c2225f81d82f209badad47bae86997504")
        p=json.loads(raw)
        self.assertTrue(review(p,json.loads((EX/"clipped.json").read_bytes()))["matched"])
        self.assertEqual(len(review(p,json.loads((EX/"default.json").read_bytes()))["wrong"]),18)

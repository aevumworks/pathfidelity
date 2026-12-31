import json,tempfile
from pathlib import Path
import unittest
from quantization_file_review import compare

class QuantizationFileTests(unittest.TestCase):
    def test_stale_source_pin_before_decode(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"source.png";p.write_bytes(b"not decoded")
            with self.assertRaisesRegex(ValueError,"approved source"):compare(p,p,"0"*64,2,nearest=True)
            self.assertEqual(p.read_bytes(),b"not decoded")
    def test_required_policy_and_budget(self):
        for args in [{"nearest":False},{"nearest":True,"exact_if_fits":False}]:
            with self.assertRaises(ValueError):compare("a","b","0"*64,0,**args)
        with self.assertRaisesRegex(ValueError,"quality policy"):compare("a","b","0"*64,2)
    def test_archived_native_exit_codes_and_controls(self):
        expected=[1,0,1,0,0,2,1,2,2,1]
        for tag,version in (("122","12.2.0"),("130","13.0.0")):
            d=json.loads((Path(__file__).parent/f"observed-quantization-file-{tag}.json").read_text())
            self.assertEqual(d["pillow"],version)
            self.assertEqual([r["exit"] for r in d["rows"]],expected)
            for row in d["rows"]:
                self.assertTrue(row["inputs_unchanged"])
                if row["exit"]==2:self.assertIsNone(row["report"])
                else:self.assertEqual(row["report"]["accepted"],row["exit"]==0)
            rows={x["name"]:x for x in d["rows"]}
            self.assertEqual(rows["gray-octree-loss"]["report"]["receipt"]["output_colors"],16)
            self.assertTrue(rows["gray-nearest-only"]["report"]["criteria"]["nearest_used_palette"])
            self.assertEqual(rows["wrong-size"]["report"]["reason"],"size-mismatch")
            self.assertEqual(rows["budget"]["report"]["reason"],"palette-budget")

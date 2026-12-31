import unittest
from replay_svg_aria_ax import APPROVED,VARIANTS,compare,extract
class AXTest(unittest.TestCase):
    def test_root(self):
        source={"backendDOMNodeId":23,"ignored":False,"role":{"value":"image"},"name":{"value":"Delivery Receipt"},"description":{"value":"Two checks"}}
        self.assertEqual(extract([{"backendDOMNodeId":1},source],23),APPROVED)
        with self.assertRaises(ValueError):extract([source,source],23)
        with self.assertRaises(ValueError):extract([source],24)
    def test_compare(self):
        rows={k:dict(APPROVED) for k in VARIANTS}
        rows["default"]["description"]=None
        self.assertFalse(compare(rows)["default"]["match"])
        self.assertTrue(compare(rows)["preserve-both"]["match"])
        rows["fixture"]["name"]="broken"
        with self.assertRaises(ValueError):compare(rows)

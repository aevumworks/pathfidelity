import json
from pathlib import Path
import unittest
from png_colour_receipt import compare,inventory
from png_gamma_replay import fixture,chunk

class PNGColourTests(unittest.TestCase):
    def test_actual_retained_native_controls(self):
        r=json.loads(Path("observed-png-gamma.json").read_text())
        for n,g in (("untagged",None),("gamma45",45455),("linear",100000)):
            self.assertEqual(compare(fixture(None),fixture(g)),r["receipts"][n])
        self.assertEqual(r["raw_rgb"]["untagged"],r["raw_rgb"]["linear"])
        self.assertEqual(r["linear_browser_changed_pixels"],4)
        self.assertNotEqual(r["browser_rgba"]["untagged"],r["browser_rgba"]["linear"])
        self.assertEqual(r["inkscape_rgba"]["untagged"],r["inkscape_rgba"]["linear"])
    def test_crc_truncation_duplicate_and_split_idat(self):
        original=fixture(None)
        pos=33
        size=int.from_bytes(original[pos:pos+4],"big")
        data=original[pos+8:pos+8+size]
        split=original[:pos]+chunk(b"IDAT",data[:2])+chunk(b"IDAT",data[2:])+original[pos+12+size:]
        self.assertTrue(compare(original,split)["matches"])
        for invalid in (original[:-1],original[:-1]+b"x",original+chunk(b"tEXt",b"x"),
                        original[:pos]+chunk(b"acTL",b"12345678")+original[pos:],
                        original[:pos]+chunk(b"gAMA",b"\0\0\0\0")+original[pos:]):
            with self.assertRaises(ValueError):inventory(invalid)

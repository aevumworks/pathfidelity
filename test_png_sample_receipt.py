import importlib.util
import json
from pathlib import Path
import struct
import unittest
from io import BytesIO
from png_gamma_replay import fixture,chunk
from png_sample_receipt import compare

@unittest.skipUnless(importlib.util.find_spec("PIL"),"optional native Pillow")
class PNGSampleReceiptTests(unittest.TestCase):
    def test_actual_save_and_recompression(self):
        from PIL import Image,PngImagePlugin
        reference=fixture(100000)
        with Image.open(BytesIO(reference)) as i:
            default=BytesIO();i.save(default,format="PNG")
            metadata=PngImagePlugin.PngInfo();metadata.add(b"gAMA",struct.pack(">I",100000))
            preserved=BytesIO();i.save(preserved,format="PNG",pnginfo=metadata,compress_level=0)
        a=compare(reference,default.getvalue());b=compare(reference,preserved.getvalue())
        self.assertTrue(a["decoded_rgb_matches"]);self.assertFalse(a["matches"])
        self.assertTrue(b["matches"]);self.assertFalse(b["compressed_idat_matches"])
        observed=json.loads(Path("observed-png-save-gamma.json").read_text())["cases"]
        for n,r in (("pillow_default",a),("pillow_preserved_recompressed",b)):
            # Compressed bytes may vary between zlib builds; compare the
            # actual decoded and declaration gate rather than one digest.
            self.assertEqual(r["matches"],observed[n]["receipt"]["matches"])
            self.assertEqual(r["colour_declarations_match"],observed[n]["receipt"]["colour_declarations_match"])
    def test_unsupported_shape_before_native_decode(self):
        source=fixture(None)
        huge=source[:8]+chunk(b"IHDR",struct.pack(">IIBBBBB",65535,65535,8,2,0,0,0))+source[33:]
        with self.assertRaises(ValueError):compare(source,huge)

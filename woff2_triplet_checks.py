"""Native optional adapter controls, invoked only with exact supported FontTools."""
import unittest
from fontTools.ttLib.woff2 import WOFF2GlyfTable
from fontTools.ttLib.tables._g_l_y_f import Glyph
from woff2_triplet_batch import decode_batch,triplet_bytes
from woff2_triplet_native import run
class TripletTests(unittest.TestCase):
    def test_exact(self):
        for n in (1,5,32):
            a,_=run(n,8,'native');b,_=run(n,8,'window');self.assertEqual(a['meaning_sha256'],b['meaning_sha256'])
    def test_truncated(self):
        t=WOFF2GlyfTable('glyf');t.flagStream=b'\x7f';t.glyphStream=b'\x01';g=Glyph();g.endPtsOfContours=[0]
        with self.assertRaises(ValueError):decode_batch(t,[g])
        self.assertEqual(t.flagStream,b'\x7f');self.assertEqual(t.glyphStream,b'\x01')
    def test_leave_tail(self):
        t=WOFF2GlyfTable('glyf');t.flagStream=b'\x00\x7f';t.glyphStream=b'\x01\x02\x03\x04\x05';g=Glyph();g.endPtsOfContours=[0]
        decode_batch(t,[g]);self.assertEqual(t.flagStream,b'\x7f');self.assertEqual(t.glyphStream,b'\x02\x03\x04\x05')
if __name__=='__main__':unittest.main()

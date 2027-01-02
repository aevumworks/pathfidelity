import unittest
from text_ink_preflight import contains, measure, replay


class Bounds(unittest.TestCase):
    def test_half_open(self):
        self.assertTrue(contains((0,0,2,2), (0,0,2,2)))
        self.assertFalse(contains((0,0,2,2), (0,0,3,2)))

    def test_native(self):
        from PIL import __version__
        rows = replay()['rows']
        self.assertEqual(len(rows),108)
        self.assertTrue(all(r['explicit_contains'] for r in rows))
        wrong = [r for r in rows if not r['advertised_contains']]
        self.assertEqual(len(wrong), {'11.3.0':0, '13.0.0':14}[__version__])
        self.assertTrue(all(r['mode']=='1' for r in wrong))

    def test_insufficient_padding(self):
        from PIL import ImageFont
        with self.assertRaises(ValueError):
            measure('Hello', ImageFont.load_default(), '1','lt',(0,0),(8,8))

from importlib.util import find_spec
import itertools
import shutil
import unittest
from paint_order_witness import normalize,compare,NORMAL
from paint_order_replay import declarations,replay


class PaintOrderTest(unittest.TestCase):
    def test_explicit_keyword_completion(self):
        self.assertEqual(normalize(None),NORMAL)
        self.assertEqual(normalize('normal'),NORMAL)
        for n in (1,2,3):
            for p in itertools.permutations(NORMAL,n):
                a=normalize(' '.join(p));self.assertEqual(a[:n],p)
                self.assertEqual(set(a),set(NORMAL));self.assertTrue(compare(' '.join(p),' '.join(a))['same_order'])
        self.assertFalse(compare('stroke','normal')['same_order'])
        for invalid in ('','fill fill','inherit','var(--order)','normal fill','fill, stroke'):
            with self.assertRaises(ValueError):normalize(invalid)

    @unittest.skipUnless(shutil.which('inkscape') and find_spec('PIL'),'requires Inkscape/Pillow')
    def test_native_abbreviations_and_overlap_order(self):
        r=replay();self.assertEqual(r['declarations'],16)
        self.assertEqual(r['distinct_renderings'],6)
        self.assertTrue(all(x['matches_full'] for x in r['rows']))
        self.assertTrue(all(x['alpha_mask_changed_vs_normal']==0 for x in r['rows']))
        self.assertEqual({x['resolved'] for x in r['rows']}, {' '.join(p) for p in itertools.permutations(NORMAL)})
        normal=next(row for row in r['rows'] if row['declaration']=='normal')
        self.assertEqual(normal['pixels_changed_vs_normal'],0)
        self.assertTrue(all((row['pixels_changed_vs_normal']==0)==(row['resolved']=='fill stroke markers') for row in r['rows']))

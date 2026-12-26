from fractions import Fraction
from importlib.util import find_spec
import shutil
import unittest
from symbol_map import symbol_mapping
from symbol_viewport_replay import replay


class SymbolMapTests(unittest.TestCase):
    def test_exact_mapping_and_refusal(self):
        self.assertEqual(symbol_mapping("10 20 20 10",None,"15","18","80","60"),(4,0,0,4,-25,-52))
        self.assertEqual(symbol_mapping("10 20 20 10","none","15","18","80","60"),(4,0,0,6,-25,-102))
        self.assertEqual(symbol_mapping("10 20 20 10","xMaxYMin slice","15","18","80","60"),(6,0,0,6,-85,-102))
        self.assertEqual(symbol_mapping("0 0 3 3",None,"-2","1.5","1","1"),(Fraction(1,3),0,0,Fraction(1,3),-2,Fraction(3,2)))
        for vb,aspect,x,y,w,h in [(None,None,"0","0","1","1"),("0 0 3 3","wrong","0","0","1","1"),
                                  ("0 0 3 3",None,"1%","0","1","1"),("0 0 3 3",None,"0","0","0","1")]:
            with self.assertRaises(ValueError):symbol_mapping(vb,aspect,x,y,w,h)

    @unittest.skipUnless(shutil.which("inkscape") and find_spec("PIL"),"requires Inkscape and Pillow")
    def test_actual_symbol_mapping_not_translation(self):
        result=replay()
        for aspect in ("xMidYMid meet","none","xMaxYMin slice"):
            self.assertEqual(result[aspect]["mapped_rgba_mismatches"],0)
            self.assertGreater(result[aspect]["translation_only_rgba_mismatches"],0)
        self.assertGreater(result["slice_explicit_clip_mismatches"],0)

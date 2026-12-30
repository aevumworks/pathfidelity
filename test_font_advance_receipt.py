import unittest
from font_advance_receipt import review
class FontAdvance(unittest.TestCase):
    def test_exact_roster_and_size(self):
        p={'size_px':100,'runs':[{'id':'pair','text':'AV','advance_64':5440},{'id':'single','text':'A','advance_64':3200}]};r={'size_px':100,'runs':[{'id':'single','advance_64':3200},{'id':'pair','advance_64':5440}]}
        self.assertTrue(review(p,r)['matches']);self.assertFalse(review(p,dict(r,size_px=50))['matches'])
        self.assertEqual(review(p,dict(r,runs=[{'id':'single','advance_64':3200},{'id':'pair','advance_64':6400}]))['changed_runs'],['pair'])
        self.assertEqual(review(p,dict(r,runs=[r['runs'][0]]))['missing_runs'],['pair'])
        with self.assertRaises(ValueError):review(p,dict(r,runs=[r['runs'][0],r['runs'][0]]))
    def test_invalid_advance(self):
        p={'size_px':100,'runs':[{'id':'pair','text':'AV','advance_64':5440}]}
        for value in (True,5440.0,-1):
            with self.assertRaises(ValueError):review(p,{'size_px':100,'runs':[{'id':'pair','advance_64':value}]})
    def test_direction_is_part_of_approved_layout(self):
        p={'size_px':100,'direction':'ttb','runs':[{'id':'pair','text':'AB','advance_64':12160}]}
        r={'size_px':100,'direction':'ttb','runs':[{'id':'pair','advance_64':12160}]}
        self.assertTrue(review(p,r)['matches'])
        self.assertFalse(review(p,dict(r,direction='ltr'))['matches'])
        self.assertFalse(review(p,{k:v for k,v in r.items() if k!='direction'})['matches'])
        with self.assertRaises(ValueError):review(dict(p,direction='unknown'),r)

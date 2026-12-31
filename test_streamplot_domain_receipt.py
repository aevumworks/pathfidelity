import copy
import unittest
from streamplot_domain_receipt import expected,review

def plan(kind="linear",values=(2.,5.,13.),lo=None,hi=None):
    return {"normalization":kind,"values_hex":[x.hex() for x in values],"vmin_hex":None if lo is None else lo.hex(),"vmax_hex":None if hi is None else hi.hex()}

def obs(p,n=2,k=1):return {**expected(p),"arrow_count":n,"distinct_arrow_colors":k}

class Tests(unittest.TestCase):
    def test_automatic_and_partial_explicit(self):
        for p,lo,hi in [(plan(),2.,13.),(plan(lo=1.),1.,13.),(plan(hi=15.),2.,15.)]:
            self.assertEqual(expected(p)["vmin_hex"],lo.hex());self.assertEqual(expected(p)["vmax_hex"],hi.hex())
    def test_first_arrow_collapsed_wrong_bounds(self):
        p=plan();a=obs(p);a["vmin_hex"]=a["vmax_hex"]=(4.).hex()
        r=review(p,a);self.assertFalse(r["matched"]);self.assertTrue(r["collapsed_domain"])
    def test_constant_domain_is_not_wrong(self):
        p=plan(values=(3.,3.));r=review(p,obs(p))
        self.assertTrue(r["matched"]);self.assertTrue(r["collapsed_domain"])
    def test_signed_zero_numeric_equivalence(self):
        p=plan(values=(-0.,0.));a=obs(p);a["vmin_hex"]=(0.).hex()
        self.assertTrue(review(p,a)["matched"])
    def test_wrong_norm_and_missing_bound(self):
        p=plan();a=obs(p);a["normalization"]="log";a["vmax_hex"]=None
        r=review(p,a);self.assertFalse(r["axes"]["normalization"]);self.assertFalse(r["axes"]["vmax_hex"])
    def test_log_nonpositive_and_inverted_domain(self):
        for p in (plan("log",values=(0.,1.)),plan(lo=100.)):
            with self.assertRaises(ValueError):expected(p)
    def test_arrow_diagnostic_does_not_change_domain_verdict(self):
        p=plan();self.assertTrue(review(p,obs(p,20,1))["matched"])
        with self.assertRaises(ValueError):review(p,obs(p,1,2))

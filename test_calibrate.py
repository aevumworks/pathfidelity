from fractions import Fraction as F
import unittest
from calibrate import compress, parse, uniform, report
from topology import verify

# Unequal near-wall gap and different digits elsewhere make budget tradeoffs visible.
SOURCE = "M1 0L9.0049 .0049L9 9.106L1 9.106ZM1.004 2L1.004 8L7.006 8L7.006 2Z"
BUDGET = F(71,10000)

class CalibrationTests(unittest.TestCase):
    def test_adaptive_avoids_near_wall_contact(self):
        source = parse(SOURCE)
        low = report(source, uniform(source,2), BUDGET)
        self.assertFalse(low["passes"])
        self.assertIn("rings touch",low["reason"])
        result = report(source,compress(source,BUDGET,4),BUDGET)
        high = report(source,uniform(source,3),BUDGET)
        self.assertTrue(result["passes"])
        self.assertTrue(high["passes"])
        self.assertLess(result["bytes"],high["bytes"])

    def test_no_movement_at_zero_budget(self):
        source=parse(SOURCE)
        self.assertEqual(compress(source,F(0),4),source)
        self.assertEqual(verify(source,source,F(0)),0)

    def test_exact_ties_to_even(self):
        self.assertEqual(uniform((((F("0.005"),F("-0.015")),),),2),((((F(0),F("-.02"))),),))

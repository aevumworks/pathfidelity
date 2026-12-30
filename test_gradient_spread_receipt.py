import unittest
from fractions import Fraction
from gradient_spread_receipt import position,compare
class SpreadTests(unittest.TestCase):
    def test_exact_negative_positive_phase(self):
        for source,w in [('-3/4',(0,Fraction(1,4),Fraction(3,4))),('-1/4',(0,Fraction(3,4),Fraction(1,4))),('5/4',(1,Fraction(1,4),Fraction(3,4))),('7/4',(1,Fraction(3,4),Fraction(1,4))),('2',(1,0,0))]:
            self.assertEqual(tuple(position(source,m) for m in ('pad','repeat','reflect')),w)
    def test_wrong_default_and_refusal(self):
        p={'start':'#000000','end':'#ffffff','t':'-3/4','color_interpolation':'sRGB','tolerance':2,'spread_method':'repeat'}
        self.assertTrue(compare(p,[64,64,64,255])['matched']);self.assertFalse(compare(p,[0,0,0,255])['matched'])
        for t in ('1.25','1/0','101','1/10000000'):
            with self.assertRaises(ValueError):position(t,'repeat')
        with self.assertRaises(ValueError):compare(p,[64,64,64,0])

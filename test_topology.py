from fractions import Fraction
import unittest
from topology import signature, verify

def box(x,y,a,b):
    return ((x,y),(a,y),(a,b),(x,b))

class TopologyTests(unittest.TestCase):
    def test_touch(self):
        with self.assertRaisesRegex(ValueError,"touch"):
            signature((box(0,0,10,10),box(1,0,9,9)))

    def test_nesting_and_direction(self):
        o,h=box(0,0,6,6),box(2,2,3,3)
        self.assertEqual(signature((o,h[::-1])), ((1,-1),((False,False),(True,False))))
        with self.assertRaisesRegex(ValueError,"nesting"):
            verify((o,h),(o,box(7,2,8,3)),8)
        with self.assertRaisesRegex(ValueError,"winding"):
            verify((o,h),(o,h[::-1]),8)

    def test_cross_self_and_backtrack(self):
        for poly in (((0,0),(3,3),(1,4),(4,0)),((0,0),(3,0),(1,0),(3,3),(0,3))):
            with self.subTest(poly=poly),self.assertRaises(ValueError):
                signature((poly,))

    def test_exact_diagonal_budget(self):
        xy=Fraction(1,100)
        source=(box(0,0,1,1),)
        target=(box(xy,xy,1+xy,1+xy),)
        with self.assertRaisesRegex(ValueError,"budget"):
            verify(source,target,Fraction(14,1000))
        self.assertEqual(verify(source,target,Fraction(15,1000)),Fraction(2,10000))

    def test_collinear_forward_supported(self):
        self.assertEqual(signature((((0,0),(1,0),(2,0),(2,1),(0,1)),)),((1,),((False,),)))

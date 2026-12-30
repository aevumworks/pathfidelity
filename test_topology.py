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


    def test_ring_bounds_exact_rectangular_oracle(self):
        # Closed rectangles with rational positions: independent interval
        # relation predicts containment, disjointness and invalid contact.
        from itertools import combinations
        from fractions import Fraction as F
        rectangles = [(F(x,3), F(y,5), F(x+w,3), F(y+h,5))
                      for x in (-3,0,3) for y in (-2,0,2)
                      for w,h in ((1,1),(3,2),(6,4))]
        for a,b in combinations(rectangles,2):
            contains = lambda outer, inner: (outer[0]<inner[0] and outer[1]<inner[1]
                                             and inner[2]<outer[2] and inner[3]<outer[3])
            separated = a[2]<b[0] or b[2]<a[0] or a[3]<b[1] or b[3]<a[1]
            with self.subTest(a=a,b=b):
                if separated or contains(a,b) or contains(b,a):
                    expected = ((1,-1), ((False,contains(b,a)),(contains(a,b),False)))
                    self.assertEqual(signature((box(*a),box(*b)[::-1])), expected)
                else:
                    with self.assertRaisesRegex(ValueError,"rings touch or cross"):
                        signature((box(*a),box(*b)))

    def test_overlapping_bounds_are_not_containment_or_collision(self):
        # Disjoint triangles with overlapping bounding rectangles.
        a=((0,0),(4,0),(0,4))
        b=((3,3),(4,1),(4,4))
        self.assertEqual(signature((a,b)), ((1,1),((False,False),(False,False))))
        # Nonrectangular outer ring's bounding rectangle contains the
        # smaller ring, but the actual filled region does not.
        a=((0,0),(5,0),(5,1),(1,1),(1,5),(0,5))
        b=box(2,2,3,3)
        self.assertEqual(signature((a,b)), ((1,1),((False,False),(False,False))))

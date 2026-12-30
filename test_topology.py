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

    def test_self_sweep_candidate_pairs_match_closed_box_oracle(self):
        from topology import _self_candidates
        import random
        rng=random.Random(24)
        for n in (32,64,128):
            for _ in range(10):
                es=[]
                for j in range(n):
                    x,y=rng.randrange(0,100),rng.randrange(0,100)
                    es.append(((Fraction(x,3),Fraction(y,5)),(Fraction(x+rng.randrange(-3,4),3),Fraction(y+rng.randrange(-3,4),5))))
                actual=_self_candidates(es)
                self.assertIsNotNone(actual)
                oracle=[[] for _ in es]
                for i,(a,b) in enumerate(es):
                    for j in range(i+2,n):
                        if i==0 and j==n-1:continue
                        c,d=es[j]
                        if all(max(min(a[k],b[k]),min(c[k],d[k]))<=min(max(a[k],b[k]),max(c[k],d[k])) for k in (0,1)):
                            oracle[i].append(j)
                self.assertEqual(actual,oracle)
        # Dense x-overlap forces bounded fallback rather than building a
        # quadratic candidate roster.
        self.assertIsNone(_self_candidates([((0,i),(10,i+1)) for i in range(256)]))

    def test_long_ring_validity_and_crossed_pair(self):
        from fractions import Fraction as F
        for n in (40,128):
            ring=tuple((F(i,3),F(3+i%2,5)) for i in range(n))+((F(n-1,3),F(0)),(F(0),F(0)))
            self.assertEqual(signature((ring,)),((-1,),((False,),)))
            self.assertEqual(signature((ring[20:]+ring[:20],)),((-1,),((False,),)))
            self.assertEqual(signature((ring[::-1],)),((1,),((False,),)))
            bad=list(ring);bad[15],bad[18]=bad[18],bad[15]
            with self.assertRaisesRegex(ValueError,"self-intersecting"):
                signature((tuple(bad),))

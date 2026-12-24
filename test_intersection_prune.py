from fractions import Fraction
from itertools import product
import random
import unittest
from unittest.mock import patch

from topology import between, intersects, orient


def reference(a, b, c, d):
    u, v, w, x = orient(a,b,c), orient(a,b,d), orient(c,d,a), orient(c,d,b)
    return ((u*v < 0 and w*x < 0) or (u == 0 and between(a,b,c))
            or (v == 0 and between(a,b,d)) or (w == 0 and between(c,d,a))
            or (x == 0 and between(c,d,b)))


class IntersectionPruneTests(unittest.TestCase):
    def test_all_small_grid_segments_including_points_and_touches(self):
        points = list(product(range(-1, 2), repeat=2))
        for a,b,c,d in product(points, repeat=4):
            self.assertEqual(intersects(a,b,c,d), reference(a,b,c,d), (a,b,c,d))

    def test_rational_coordinates(self):
        rng = random.Random(457)
        for _ in range(2000):
            points = [tuple(Fraction(rng.randint(-10,10), rng.randint(1,7))
                            for _ in range(2)) for _ in range(4)]
            self.assertEqual(intersects(*points), reference(*points), points)


    def test_complete_compressor_reports_on_near_contact_fixtures(self):
        from calibrate import compress, report, uniform
        from sweep import cases
        budget = Fraction(71, 10000)

        def reports(source):
            return [report(source, source, budget),
                    *[report(source, uniform(source, p), budget) for p in (2, 3, 4)],
                    report(source, compress(source, budget, 4), budget)]

        for source in cases(count=4):
            with patch("topology.intersects", reference):
                expected = reports(source)
            self.assertEqual(reports(source), expected)

from fractions import Fraction
import unittest

from area_witness import compare, fill_areas
from pathsyntax import parse


class AreaTests(unittest.TestCase):
    def test_nested_same_winding(self):
        path = parse("M0 0L10 0L10 10L0 10ZM2 2L8 2L8 8L2 8ZM4 4L6 4L6 6L4 6Z")
        r = fill_areas(path)
        self.assertEqual(r["evenodd"], 68)
        self.assertEqual(r["nonzero"], 100)
        self.assertEqual(r["ring_areas"], [100, 36, 4])

    def test_nested_alternating_winding(self):
        path = parse("M0 0L10 0L10 10L0 10ZM2 2L2 8L8 8L8 2ZM4 4L6 4L6 6L4 6Z")
        r = fill_areas(path)
        self.assertEqual(r["nonzero"], 68)
        self.assertEqual(r["evenodd"], 68)

    def test_disjoint_areas_add(self):
        path = parse("M0 0L1 0L1 1L0 1ZM2 0L2 1L3 1L3 0Z")
        self.assertEqual(fill_areas(path)["nonzero"], 2)
        self.assertEqual(fill_areas(path)["evenodd"], 2)

    def test_small_move_large_relative_area_change(self):
        a = parse("M0 0L.0149 0L.0149 1L0 1Z")
        b = parse("M0 0L.01 0L.01 1L0 1Z")
        result = compare(a, b, Fraction(".005"), True)
        self.assertEqual(result["fill"]["evenodd"]["relative_delta"], "-49/149")
        self.assertEqual(result["fill"]["nonzero"]["relative_delta"], "-49/149")

    def test_equal_total_area_can_conceal_ring_changes(self):
        a = parse("M0 0L1 0L1 1L0 1ZM2 0L3 0L3 1L2 1Z")
        b = parse("M0 0L.99 0L.99 1L0 1ZM2 0L3.01 0L3.01 1L2 1Z")
        r = compare(a, b, Fraction(".01"), True)
        self.assertEqual(r["fill"]["evenodd"]["delta"], "0")
        self.assertEqual(r["fill"]["nonzero"]["delta"], "0")
        self.assertEqual([row["delta"] for row in r["ring_areas"]], ["-1/100", "1/100"])

    def test_invalid_topology_refused(self):
        a = parse("M0 0L1 0L1 1L0 1Z")
        b = parse("M0 0L1 1L1 0L0 1Z")
        with self.assertRaises(ValueError):
            compare(a, b, Fraction(1))

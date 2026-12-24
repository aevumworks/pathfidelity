import unittest
from fractions import Fraction
from boundary_equivalence import canonical, compare
from pathsyntax import parse
from topology import verify


class BoundaryTests(unittest.TestCase):
    def test_actual_optimizer_observed_collinear_removal(self):
        # Absolute expansion of the SVGO 4.0.0 H/V fixture in README.
        before=parse("M0 0L2 0L4 0L4 2L4 4L0 4L0 2ZM1 1L1 2L1 3L3 3L3 1Z")
        after=parse("M0 0L4 0L4 4L0 4L0 2ZM1 1L1 3L3 3L3 1Z")
        with self.assertRaises(ValueError):
            verify(before,after,Fraction(0))
        r=compare(before,after)
        self.assertEqual((r["source_vertices"],r["candidate_vertices"]),(12,9))
        self.assertEqual((r["source_canonical_corners"],r["candidate_canonical_corners"]),(8,8))
        self.assertTrue(r["same_exact_directed_boundary"])

    def test_start_and_ring_order_invariant(self):
        a=parse("M0 0L4 0L4 4L0 4ZM1 1L1 3L3 3L3 1Z")
        b=parse("M3 3L3 1L1 1L1 2L1 3ZM4 4L0 4L0 0L2 0L4 0Z")
        self.assertEqual(canonical(a),canonical(b))

    def test_reversal_and_equal_area_translation_not_erased(self):
        a=parse("M0 0L4 0L4 4L0 4Z")
        for b in ("M0 0L0 4L4 4L4 0Z","M1 0L5 0L5 4L1 4Z",
                  "M0 0L4 0L4 4L0 4.001Z"):
            self.assertFalse(compare(a,parse(b))["same_exact_directed_boundary"])

    def test_reject_input_contacts_and_backtracking(self):
        for d in ("M0 0L4 0L2 0L4 4L0 4Z",
                  "M0 0L4 0L4 4L0 4ZM0 1L2 1L2 3L0 3Z"):
            with self.assertRaises(ValueError):
                canonical(parse(d))

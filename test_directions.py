from fractions import Fraction as F
import unittest

from calibrate import report
from direction_witness import compare, STRESS
from pathsyntax import parse
from topology import verify


class DirectionTests(unittest.TestCase):
    def test_stress_icon(self):
        result = compare(STRESS)
        self.assertFalse(result["uniform_2"]["passes"])
        self.assertTrue(result["uniform_3"]["passes"])
        self.assertEqual(result["uniform_3"]["bytes"], 162)
        self.assertTrue(result["default"]["passes"])
        self.assertFalse(result["default_rechecked"]["passes"])
        self.assertTrue(result["grouped"]["passes"])
        for mode in ("default", "grouped"):
            self.assertEqual(result[mode]["bytes"], 122)
            self.assertEqual(result[mode]["squared_displacement"], "29/640000")
        a, b = parse(result["default"]["path"])[1][5:7]
        self.assertEqual(a[0], b[0])
        self.assertNotEqual(a[1], b[1])
        a, b = parse(result["grouped"]["path"])[1][5:7]
        self.assertLess(a[0], b[0])
        self.assertEqual(a[1], b[1])

    def test_diagonal_quarter_turn_and_reversal(self):
        source = parse("M0 0 2 1 1 3Z")
        for d in ("M0 0 -1 2 -3 1Z", "M0 0 -2 -1 -1 -3Z"):
            with self.subTest(path=d):
                candidate = parse(d)
                verify(source, candidate, 10)
                with self.assertRaisesRegex(ValueError, "90 degrees"):
                    verify(source, candidate, 10, keep_directions=True)

    def test_axis_protection_includes_closing_edge(self):
        for original, tilted in (
            ("M0 0 2 1 0 3Z", "M0 0 2 1 .1 3Z"),
            ("M0 0 1 2 3 0Z", "M0 0 1 2 3 .1Z"),
        ):
            with self.subTest(path=original):
                source, candidate = parse(original), parse(tilted)
                self.assertTrue(report(source, candidate, F(".1"))["passes"])
                with self.assertRaisesRegex(ValueError, "axis-aligned"):
                    verify(source, candidate, F(".1"), keep_directions=True)

    def test_small_diagonal_tilt_is_allowed(self):
        source, candidate = parse("M0 0 2 1 1 3Z"), parse("M0 0 2 1.1 1 3Z")
        self.assertEqual(verify(source, candidate, F(".1"), keep_directions=True), F(".01"))

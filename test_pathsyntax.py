import itertools
import unittest
from fractions import Fraction as F

from pathsyntax import decimal_token, parse, serialize


class PathSyntaxTests(unittest.TestCase):
    def test_svg2_separators_and_compound_paths(self):
        d = "\f M+00.6.5 L1 \t, .5, 0-3Z\nM0\r+0L1,0L0\f1Z "
        rings = parse(d)
        self.assertEqual(rings, (
            ((F(3, 5), F(1, 2)), (1, F(1, 2)), (0, -3)),
            ((0, 0), (1, 0), (0, 1)),
        ))
        self.assertTrue(all(type(v) is F for r in rings for p in r for v in p))
        self.assertEqual(serialize(rings), "M.6.5 1 .5 0-3ZM0 0 1 0 0 1Z")
        self.assertEqual(parse(serialize(rings)), rings)

    def test_repeated_points_are_not_repaired(self):
        self.assertEqual(parse("M0 0 1 0 0 1 0 0Z"),
                         (((0, 0), (1, 0), (0, 1), (0, 0)),))
        self.assertEqual(serialize(parse("M0 0 0 0 0 0Z")), "M0 0 0 0 0 0Z")

    def test_high_precision_without_float_or_context_rounding(self):
        token = "9007199254740993.00000000000000000000000000000000001"
        d = f"M{token} 0 1 0 0 1Z"
        self.assertEqual(serialize(parse(d)), d)
        self.assertEqual(decimal_token(F(-1, 800)), "-.00125")
        self.assertEqual(decimal_token(F("-0.0")), "0")
        self.assertEqual(decimal_token(F("12.30500")), "12.305")

    def test_compact_numeric_boundaries(self):
        values = [F(v) for v in ("-10", "-.05", "0", ".1", ".07", "2", "2.5")]
        for a, b in itertools.product(values, repeat=2):
            rings = (((a, b), (a, b), (a, b)),)
            encoded = serialize(rings)
            self.assertEqual(parse(encoded), rings, encoded)
            self.assertEqual(serialize(parse(encoded)), encoded)

    def test_reject_bad_separators_pairs_and_endings(self):
        for d in ("", " ", "M", "Z", "L0 0 1 0 1 1Z", "M0 0Z", "M0 0 1 0Z",
                  "M,0 0 1 0 1 1Z", "M0,,0 1 0 1 1Z", "M0 0, L1 0 1 1Z",
                  "M0 0L,1 0 1 1Z", "M0 0L1 0 1 1,Z", "M0 0 1 0 1 1ZZ",
                  "M0 0 1 0 1 1LZ", "M0 0 1 0 1 1", "M0 0 1 0 1 1Z M0 0",
                  "M0 0 1 0 1 1M1 1 2 2 1 2Z", "M0L0 1 0 1 1Z",
                  "M0 0 1 0 1 1 9Z", "M0 0 1 0 1 1Z,", "M0 0 1 0 1 1Z L1 2Z"):
            with self.subTest(d=d), self.assertRaises(ValueError):
                parse(d)

    def test_reject_unsupported_syntax(self):
        for fragment in ("1e2", "1.", "NaN", "Inf", "1/2", "0_1", "０",
                         "1\u00a0", "1\v", "0x10", "--1", "+."):
            with self.subTest(fragment=fragment), self.assertRaises(ValueError):
                parse(f"M{fragment} 0 1 0 1 1Z")
        for d in ("m0 0 1 0 1 1Z", "M0 0 1 0 1 1z", "M0 0l1 0 1 1Z",
                  "M0 0H1V1Z", "M0 0C1 0 0 1 1 1Z", "M0 0 1 0 1 1Z scale(2)",
                  '<path d="M0 0 1 0 1 1Z"/>'):
            with self.subTest(d=d), self.assertRaises(ValueError):
                parse(d)

    def test_reject_lossy_and_malformed_output(self):
        for v in (F(1, 3), F(-1, 600), True, 0.1, "0.5"):
            with self.subTest(v=v), self.assertRaises(ValueError):
                decimal_token(v)
        for rings in ((), ((),), (((0, 0), (0, 1)),), (((0, 1), (1,), (0, 0)),)):
            with self.subTest(rings=rings), self.assertRaises(ValueError):
                serialize(rings)


if __name__ == "__main__":
    unittest.main()

import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from pathsyntax import parse
from replay_simple_icons import classify, keep_positions, metrics, normalize_icon_path, read_pinned_asset


class SimpleIconsReplayTests(unittest.TestCase):
    def test_normalize_relative_lines_and_move_after_close(self):
        source = normalize_icon_path("m1 2 3 0 0 3zm6 5 2-1 2 1 0 3-4 0 0-3z")
        self.assertEqual(source, parse("M1 2 4 2 4 5ZM7 7 9 6 11 7 11 10 7 10Z"))

    def test_refuse_inputs_outside_the_adapter_subset(self):
        for data in ("M0 0H2V2Z", "M0 0 L3 1 3 3",
                     "M0 0L1 0L1 1ZL2 2", "M0 0M1 0 1 1Z",
                     "M0 0 3 0 3 . Z"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                normalize_icon_path(data)

    def test_hash_mismatch_stops_before_parsing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "not-the-source.svg"
            path.write_text("not even XML", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                read_pinned_asset(path)

    def test_contact_and_crossing_classification(self):
        source = parse("M0 0 1 0 1 1 0 1ZM1.001 0 2 0 2 1 1.001 1Z")
        touching = parse("M0 0 1 0 1 1 0 1ZM1 0 2 0 2 1 1 1Z")
        crossing = parse("M0 0 1 0 1 1 0 1ZM.999 .001 2 .001 2 .999 .999 .999Z")
        self.assertEqual(classify(source, source), "valid")
        self.assertEqual(classify(source, touching), "contact_only")
        self.assertEqual(classify(source, crossing), "proper_crossing")

    def test_exact_match_observables_and_two_scalars(self):
        source = parse("M0 0 2.004 0 2.001 1.003 0 1Z")
        rounded = parse("M0 0 2 0 2 1 0 1Z")
        restore = keep_positions(source, rounded, ((0, 2, 0), (0, 2, 1)))
        self.assertEqual(restore, parse("M0 0 2 0 2.001 1.003 0 1Z"))
        self.assertEqual(metrics(source, restore),
                         (len("M0 0 2 0 2.001 1.003 0 1Z"),
                          Fraction(1, 62500), Fraction(1, 250000)))


if __name__ == "__main__":
    unittest.main()

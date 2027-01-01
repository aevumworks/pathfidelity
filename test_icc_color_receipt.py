import unittest
from fractions import Fraction
from unittest.mock import patch
from icc_color_receipt import compare

class TestICCReceipt(unittest.TestCase):
    def test_exact_codes(self):
        with patch("icc_color_receipt.normalized",side_effect=[((2,1),bytes([0,1,2,3,4,5])),((2,1),bytes([0,2,2,3,7,5]))]):
            r=compare(b"",b"",b"",1)
        self.assertEqual(r["max_channel_delta"],3)
        self.assertEqual(r["pixels_over_tolerance"],1)
        self.assertEqual(Fraction(r["mean_absolute_channel_delta"]),Fraction(2,3))
        self.assertFalse(r["matches"])
    def test_tolerance_and_size(self):
        with patch("icc_color_receipt.normalized",side_effect=[((1,1),bytes([1,2,3])),((1,1),bytes([2,3,3]))]):
            self.assertTrue(compare(b"",b"",b"",1)["matches"])
        with patch("icc_color_receipt.normalized",side_effect=[((1,1),bytes(3)),((2,1),bytes(6))]):
            self.assertFalse(compare(b"",b"",b"",1)["size_matches"])
    def test_invalid_threshold(self):
        for invalid in (-1,256,True):
            with self.assertRaises(ValueError):compare(b"",b"",b"",invalid)

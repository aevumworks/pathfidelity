import unittest
from nonpositive_rgb_receipt import review


class ClampReceiptTest(unittest.TestCase):
    def test_only_approved_nonpositive_channels(self):
        r=review([-0.1,0.0,1.5],[0,0,231])
        self.assertEqual(r,{"checked_components":2,"different_components":[],"matches":True})
        self.assertEqual(review([-0.1,0,1.5],[195,0,10])["different_components"],[0])
        self.assertFalse(review([1,2,3],[1,2,3])["matches"])

    def test_invalid_vectors(self):
        for a,b in [([0],[0]),([0,0,0],[0,0,256]),([float("nan"),0,0],[0,0,0]),([0,0,0],[False,0,0])]:
            with self.assertRaises(ValueError):
                review(a,b)

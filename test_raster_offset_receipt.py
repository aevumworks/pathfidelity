import unittest
from raster_offset_receipt import review,expected_position


def marker(x,y):
    return b"P3\n11 11\n255\n"+b" ".join(b"255 255 255" if (i%11,i//11)==(x,y) else b"0 0 0" for i in range(121))


class OffsetTests(unittest.TestCase):
    def test_policies(self):
        a={"size":11,"x":"-2.7","y":"2.7","policy":"nearest-away"}
        self.assertTrue(review(a,marker(2,8))["matched"])
        self.assertFalse(review(a,marker(3,7))["matched"])
        a["policy"]="toward-zero"
        self.assertTrue(review(a,marker(3,7))["matched"])
        a["x"]="-0.5";a["y"]="0.5";a["policy"]="nearest-away"
        self.assertEqual(expected_position(a),(11,4,6))
    def test_invalid(self):
        a={"size":11,"x":"0","y":"0","policy":"nearest-away"}
        with self.assertRaises(ValueError):review(a,b"P3\n11 11\n255\n0 0 0")


if __name__=="__main__":unittest.main()

from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from viewport_witness import compare, mapping, read_root


class ViewportTests(unittest.TestCase):
    def test_equal_native_size_not_resized(self):
        result = compare(("0 0 24 24", None), (None, None), [("24","24"),("48","48"),("12","12")])
        self.assertEqual([x["matched"] for x in result["viewports"]], [True,False,False])
        self.assertFalse(result["matched"])

    def test_meet_slice_and_none_with_origin(self):
        vb = "10 20 20 10"
        self.assertEqual(mapping(vb,None,"100","100"),(5,5,-50,-75))
        self.assertEqual(mapping(vb,"xMaxYMin slice","100","100"),(10,10,-200,-200))
        self.assertEqual(mapping(vb,"none","100","100"),(5,10,-50,-200))
        self.assertEqual(mapping("0 0 3 3",None,"1","1"),(Fraction(1,3),Fraction(1,3),0,0))

    def test_refuse_unsupported_formats(self):
        for vb, aspect in (("0 0 0 1",None),("0,,0,1,1",None),("0 0 1e1 1",None),
                           ("0 0 1 1","wrong"),("0 0 1 1","xMidYMid wrong")):
            with self.assertRaises(ValueError):
                mapping(vb,aspect,"20","20")
        with TemporaryDirectory() as d:
            path=Path(d)/"x.svg"
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" transform="scale(2)"/>')
            with self.assertRaises(ValueError):
                read_root(path)
            path.write_text('<!DOCTYPE svg><svg xmlns="http://www.w3.org/2000/svg"/>')
            with self.assertRaises(ValueError):
                read_root(path)


if __name__ == "__main__":
    unittest.main()

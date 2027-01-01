import unittest
from wkt_dimension_receipt import add_missing_z,review

class DimensionTests(unittest.TestCase):
    def test_m_preserved(self):
        self.assertEqual(add_missing_z('POINT M (0 1 3)','5'),'POINT ZM (0 1 5 3)')
        self.assertFalse(review('POINT M (0 1 3)','POINT M (0 1 3)','5')['matches'])
    def test_existing_z_and_m(self):
        self.assertEqual(add_missing_z('POINT ZM (0 1 2 3)','5'),'POINT ZM (0 1 2 3)')
        self.assertFalse(review('POINT ZM (0 1 2 3)','POINT Z (0 1 5)','5')['matches'])
    def test_exact_and_order(self):
        x='LINESTRING M (0.1 2 3, 0.2 4 5)'
        self.assertTrue(review(x,'LINESTRING ZM (.10 2 9 3, .20 4 9 5)','9')['matches'])
        self.assertFalse(review(x,'LINESTRING ZM (.20 4 9 5, .10 2 9 3)','9')['matches'])
    def test_reject_unsupported(self):
        for v in ['POINT EMPTY','POINT (0 1 2)','POLYGON ((0 0,1 0,0 0))','POINT M (0 1 NaN)','LINESTRING (1 2)']:
            with self.subTest(v=v),self.assertRaises(ValueError):add_missing_z(v,'1')

import unittest
from pdf_vertex_receipt import review

ROW={"page":0,"id":"mark","kind":"/Polygon","vertices":["10.5","10.25","30.5","40.25","50.5","20.75"],"rect":["10.5","10.25","50.5","40.25"]}


class VertexTests(unittest.TestCase):
    def test_order_and_decimals(self):
        self.assertTrue(review([ROW],[ROW])["matched"])
        bad=dict(ROW,vertices=["10","10","30","40","50","20"])
        self.assertEqual(review([ROW],[bad])["issues"][0]["issue"],"vertices")
        bad=dict(ROW,vertices=ROW["vertices"][2:]+ROW["vertices"][:2])
        self.assertFalse(review([ROW],[bad])["matched"])
        self.assertFalse(review([ROW],[dict(ROW,rect=["10","10","50","40"])])["matched"])
        self.assertFalse(review([ROW],[])["matched"])
        with self.assertRaises(ValueError):review([ROW],[ROW,ROW])

    def test_decimal_representation(self):
        self.assertTrue(review([ROW],[dict(ROW,vertices=[x+"0" for x in ROW["vertices"]])])["matched"])


if __name__=="__main__":unittest.main()

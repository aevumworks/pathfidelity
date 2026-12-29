import unittest
from rect_quad_receipt import rect_quad_receipt


class RectQuadTest(unittest.TestCase):
    def test_rotated(self):
        q=((0,-10),(10,0),(0,10),(-10,0))
        self.assertEqual(rect_quad_receipt(q,(-8,-1,1,8)),
                         {"contained":False,"outside_corners":[[-8,8]]})
        self.assertTrue(rect_quad_receipt(q,(-5,-5,5,5))["contained"])
        self.assertTrue(rect_quad_receipt(q[::-1],(-5,-5,5,5))["contained"])

    def test_nonparallelogram(self):
        q=((0,0),(8,0),(6,8),(2,8))
        self.assertTrue(rect_quad_receipt(q,(2,2,6,6))["contained"])
        self.assertFalse(rect_quad_receipt(q,(1,2,7,7))["contained"])

    def test_reject_unsupported(self):
        valid=((0,0),(8,0),(8,8),(0,8))
        for q,r in [(valid,(0,0,0,8)), (valid,(0,0,1.5,8)),
                    (valid,(0,0,True,8)), (valid,(8,0,0,8)),
                    ((valid[0],valid[2],valid[1],valid[3]),(0,0,2,2)),
                    (((0,0),(2,0),(3,0),(0,2)),(0,0,1,1)),
                    (((0,0),(8,0),(2,2),(0,8)),(0,0,1,1))]:
            with self.subTest(q=q,r=r), self.assertRaises(ValueError):
                rect_quad_receipt(q,r)

if __name__ == "__main__":
    unittest.main()

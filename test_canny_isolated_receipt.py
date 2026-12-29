import unittest
from canny_isolated_receipt import expected,scaled
class IsolatedGradientTest(unittest.TestCase):
    def test_extreme(self):
        self.assertTrue(expected(-32768,-32768,30000,True))
        self.assertTrue(expected(-32768,-32768,65534,False))
        self.assertFalse(expected(-32766,0,32766,True))
    def test_exact_scale(self):
        for x,y,t,l2 in ((-32768,-32768,30000,True),(-32768,32766,65534,False),
                          (32766,0,32766,True),(0,0,0,False)):
            a,b,c=scaled(x,y,t,l2);self.assertEqual(expected(x,y,t,l2), a*a+b*b>c*c if l2 else abs(a)+abs(b)>c)
    def test_refuse_unsupported(self):
        for v in ((-32767,0,0,False),(32768,0,0,True),(0,0,1,False),
                  (0,0,32768,True),(0,0,-2,False),(0,0,2,1)):
            with self.subTest(v=v),self.assertRaises(ValueError):expected(*v)

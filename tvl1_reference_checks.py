import unittest
import numpy as np
from tvl1_reference import gradient,adjoint,objective,solve


class TVL1ReferenceTests(unittest.TestCase):
    def test_gradient_adjoint_including_edges(self):
        rng=np.random.default_rng(23)
        for shape in ((1,1),(1,8),(8,1),(2,3),(8,8)):
            x=rng.normal(size=shape);p=rng.normal(size=(2,*shape))
            self.assertAlmostEqual(float((gradient(x)*p).sum()),float((x*adjoint(p)).sum()),places=10)
            self.assertTrue(np.all(gradient(x)[0,:,-1]==0))
            self.assertTrue(np.all(gradient(x)[1,-1,:]==0))

    def test_constant_known_optimum(self):
        for n in (3,5,20):
            f=np.full((n,6,7),128,dtype=np.uint8);f[0]=0
            x,r=solve(f,iterations=500)
            self.assertLess(float(np.max(np.abs(x*255-128))),.01)
            known=6*7*128/255
            self.assertAlmostEqual(r["primal"],known,places=6)
            self.assertAlmostEqual(r["dual_lower_bound"],known,places=6)
            self.assertLessEqual(r["step_product_bound"],.99)
            self.assertLess(abs(r["gap"]),1e-5)

    def test_nonconstant_certificate(self):
        f=np.random.default_rng(123).integers(0,256,(5,8,8),dtype=np.uint8)
        _,early=solve(f,iterations=10)
        x,late=solve(f,iterations=1000)
        self.assertTrue(np.all((x>=0)&(x<=1)))
        self.assertGreaterEqual(late["gap"],-1e-7)
        self.assertLess(late["gap"],.01)
        self.assertLess(late["gap"],early["gap"])
        self.assertAlmostEqual(late["primal"],objective(x,f.astype(np.float64)/255,1.0))

    def test_invalid_inputs(self):
        for f,w,i in ((np.zeros((2,2,2),np.float32),1,2),
                      (np.zeros((0,2,2),np.uint8),1,2),
                      (np.zeros((2,2,2),np.uint8),float("nan"),2),
                      (np.zeros((2,2,2),np.uint8),1,0)):
            with self.assertRaises(ValueError):
                solve(f,w,i)


if __name__=="__main__":
    unittest.main()

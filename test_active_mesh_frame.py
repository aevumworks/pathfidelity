import json,math,unittest
from pathlib import Path
from active_mesh_frame import fit
from active_mesh_bounds import read

P=read(Path(__file__).parent/'examples/active-mesh/plan.json','13b24deda662bbdabc00edd08be6de32f9bd8eddb6428a4197384a626f8a402b')
class TestFrame(unittest.TestCase):
    def test_aspect(self):
        for aspect in (.5,1.,2.,3.):
            f=fit(P,aspect);l,r,t,b,n,z=f['frustum'];self.assertAlmostEqual((r-l)/(t-b),aspect);self.assertGreater(n,0);self.assertGreater(z,n)
    def test_invalid(self):
        for a,p in ((0,.1),(float('nan'),.1),(1,.5),(1,-.1),(True,.1)):
            with self.subTest(a=a,p=p),self.assertRaises(ValueError):fit(P,a,p)
    def test_rounding_bound(self):
        q={**P,'positions':[[0,0,0],[0,0,0],[0,0,0]],'indices':None,'start':0,'count':3};f=fit(q,1);self.assertTrue(f['frustum'][1]>0)

import unittest
from active_mesh_bounds import bounds,compare

BASE={'positions':[[0,0,0],[1,0,0],[0,1,0],[100,100,100]],'indices':[0,1,2],'start':0,'count':3,'matrix':[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]}
class TestBounds(unittest.TestCase):
    def test_unused(self):
        self.assertEqual(bounds(BASE)['max'],[1.,1.,0.]);self.assertFalse(compare(BASE,{'min':[0,0,0],'max':[100,100,100]})['matched'])
    def test_transform(self):
        p={**BASE,'matrix':[0,1,0,0,-1,0,0,0,0,0,2,0,7,8,9,1]};self.assertEqual(bounds(p)['min'],[6.,8.,9.]);self.assertEqual(bounds(p)['max'],[7.,9.,9.])
    def test_invalid(self):
        for update in ({'count':0},{'start':1},{'indices':[0,1,4]},{'matrix':[0]*16}):
            with self.subTest(update=update),self.assertRaises(ValueError):bounds({**BASE,**update})
    def test_pinned_fixture(self):
        from active_mesh_bounds import read
        from pathlib import Path
        root=Path(__file__).parent/'examples/active-mesh'
        plan=read(root/'plan.json','13b24deda662bbdabc00edd08be6de32f9bd8eddb6428a4197384a626f8a402b')
        self.assertFalse(compare(plan,read(root/'whole-mesh.json'))['matched'])
        self.assertTrue(compare(plan,read(root/'active-only.json'))['matched'])

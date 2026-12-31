import unittest
from affine_area_receipt import reference,review
class TestArea(unittest.TestCase):
    def test_rank_zero_one_two(self):
        for m,rank,area in [([0,0,0,0,7,9],0,0),([1,1,1,1,0,0],1,0),([1,2,0,1,0,0],2,6),([-2,0,0,3,2,5],2,36)]:
            r=reference(dict(rect=[0,0,2,3],matrix=m))
            self.assertEqual(r['rank'],rank);self.assertEqual(r['area'],area);self.assertEqual(r['empty'],area==0)
    def test_correct_points_wrong_area(self):
        plan=dict(rect=[0,0,2,3],matrix=[1,1,1,1,0,0])
        r=reference(plan)
        actual=dict(points=r['points'],area=12,empty=False)
        self.assertEqual(review(plan,actual)['fields'],dict(points=True,area=False,empty=False))
    def test_reflection(self):
        plan=dict(rect=[0,0,1,2],matrix=[-1,0,0,1,3,4]);r=reference(plan)
        self.assertEqual(r['determinant'],-1);self.assertTrue(review(plan,{k:r[k] for k in ('points','area','empty')})['matched'])
        with self.assertRaises(ValueError):reference(dict(rect=[1,0,0,2],matrix=plan['matrix']))
    def test_invalid_observation(self):
        plan=dict(rect=[0,0,2,3],matrix=[1,0,0,1,0,0])
        r=reference(plan);actual={k:r[k] for k in ('points','area','empty')}
        for invalid in (True,float('nan'),10**1000,-1):
            with self.assertRaises(ValueError):review(plan,{**actual,'area':invalid})
if __name__=='__main__':unittest.main()

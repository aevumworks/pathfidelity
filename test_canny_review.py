import copy
import json
from pathlib import Path
import unittest
from canny_review import review
from rect_quad_review import digest
ROOT=Path(__file__).resolve().parent/"examples"/"canny"

class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.plan=(ROOT/"plan.json").read_bytes()
        self.sha=digest(self.plan)
        self.candidate=json.loads((ROOT/"observed-4.14.json").read_bytes())
    def run_review(self, candidate):
        return review(self.plan,self.sha,json.dumps(candidate).encode())
    def test_native(self):
        for version in ("4.14","5.1"):
            out=review(self.plan,self.sha,(ROOT/f"observed-{version}.json").read_bytes())
            self.assertEqual((15,10,14),(out["cases"],out["native_match"],out["halved_match"]))
    def test_stray_edge(self):
        base=self.run_review(self.candidate)
        c=copy.deepcopy(self.candidate)
        row=next(r for r in c["decisions"] if r["id"]=="optimized-off.ordinary")
        row["native"]["edges"]=[[2,15]]
        self.assertEqual(self.run_review(c)["native_match"],base["native_match"]-1)
    def test_invalid(self):
        for modify in (
            lambda c:c.update(plan_sha256="0"*64),
            lambda c:c["decisions"].pop(),
            lambda c:c["decisions"].append(c["decisions"][0]),
            lambda c:c["decisions"][0]["native"].update(shape=[5,31]),
            lambda c:c["decisions"][0]["native"].update(edges=[[2,16],[2,16]]),
            lambda c:c["decisions"][0]["native"].update(edges=[[True,16]]),
            lambda c:c["decisions"][0]["native"].update(edges=[[5,16]]),
        ):
            c=copy.deepcopy(self.candidate);modify(c)
            with self.assertRaises(ValueError):
                self.run_review(c)
        with self.assertRaises(ValueError):
            review(self.plan,"0"*64,json.dumps(self.candidate).encode())

if __name__=="__main__":
    unittest.main()

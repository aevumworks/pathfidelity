import hashlib
from pathlib import Path
import unittest
from class_title_receipt import review,main

def fixture(title="A&lt;T&gt;",extra=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg"><g class="node default" data-id="A"><text class="title"><tspan>'+title+'</tspan></text></g>'+extra+'</svg>').encode()

class ClassTitleTest(unittest.TestCase):
    def test_exact_and_different(self):
        self.assertTrue(review(fixture(),{"A":"A<T>"})["matched"])
        self.assertEqual(review(fixture("A"),{"A":"A<T>"})["changed"],[{"id":"A","expected":"A<T>","actual":"A"}])
        self.assertEqual(review(fixture(),{"B":"B"})["missing"],["B"])
        self.assertEqual(review(fixture(),{"B":"B"})["unexpected"],["A"])
    def test_duplicate_or_malformed(self):
        bad=[fixture(extra='<g class="node" data-id="A"><text class="title">A</text></g>'),fixture().replace(b'class="title"',b'class="member"'),b'<!DOCTYPE svg><svg/>']
        for raw in bad:
            with self.assertRaises(ValueError):
                review(raw,{"A":"A<T>"})
    def test_real_svg(self):
        root=Path(__file__).resolve().parent/"class-title-demo"
        plan=root/"approved.json"
        digest=hashlib.sha256(plan.read_bytes()).hexdigest()
        for name,status in (("wrong",1),("correct",0)):
            path=root/(name+".svg");before=path.read_bytes()
            self.assertEqual(main([str(path),str(plan),"--plan-sha256",digest]),status)
            self.assertEqual(path.read_bytes(),before)
        self.assertEqual(main([str(root/"correct.svg"),str(plan),"--plan-sha256","0"*64]),2)

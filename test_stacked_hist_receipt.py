import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from stacked_hist_receipt import expected,review,main

PLAN={"edges":[0,2,5],"groups":[[-1,0,2,5,6],[1,2]],"weights":[[9,2,3,4,9],[0,1]],"bottom":[3,-2]}

class Tests(unittest.TestCase):
    def test_rightmost_edge_and_zero_weights(self):
        self.assertEqual(expected(PLAN),{"cumulative":[[2,7],[2,8]],"rectangles":[[[0,2,3,2],[2,3,-2,7]],[[0,2,5,0],[2,3,5,1]]]})
    def test_correct_count_does_not_prove_geometry(self):
        actual=expected(PLAN);actual["rectangles"][0][0][3]=-1
        self.assertEqual(review(PLAN,actual)["axes"],{"cumulative":True,"rectangles":False})
    def test_missing_and_wrong_bin(self):
        for change in ("missing","width","location"):
            a=expected(PLAN)
            if change=="missing":a["rectangles"].pop()
            else:a["rectangles"][0][0][0 if change=="location" else 1]+=1
            self.assertFalse(review(PLAN,a)["matched"])
    def test_reject_noninteger_plan(self):
        for key,val in (("edges",[0,2,2]),("weights",[[True]*5,[1,1]]),("bottom",[0,2**53])):
            p=copy.deepcopy(PLAN);p[key]=val
            with self.assertRaises(ValueError):expected(p)
    def test_cli_exact_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"p.json";q=Path(d)/"q.json"
            p.write_text(json.dumps(PLAN));q.write_text(json.dumps(expected(PLAN)))
            with patch("builtins.print"):
                self.assertEqual(main([str(p),str(q),"--require-approved-sha256","0"*64]),2)
                self.assertEqual(main([str(p),str(q),"--require-approved-sha256",hashlib.sha256(p.read_bytes()).hexdigest()]),0)

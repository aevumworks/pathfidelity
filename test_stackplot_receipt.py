import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from stackplot_receipt import expected,review,main

class StackTests(unittest.TestCase):
    def test_prefix_missingness_at_each_layer(self):
        plan=[[1,None,3],[2,2,None],[4,4,4]]
        self.assertEqual(expected(plan),[[[[0,0,1]],[[2,0,3]]],[[[0,1,3]]],[[[0,3,7]]]])
    def test_zero_is_not_missing(self):
        self.assertEqual(expected([[0,1]]),[[[[0,0,0],[1,0,1]]]])
    def test_wrong_height_bridge_and_layer_roster(self):
        plan=[[1,None,3],[2,2,2]]
        want=expected(plan)
        for actual in (want[:-1],list(reversed(want)),[[[[0,0,1],[2,0,3]]],*want[1:]]):
            self.assertFalse(review(plan,actual)['matched'])
        actual=copy.deepcopy(want);actual[0][0][0][2]=999
        self.assertEqual(review(plan,actual)['bad_layers'],[0])
    def test_input_and_observation_validation(self):
        for plan in ([[True]],[[1],[]],[[2**53]],[[2**53-1],[1]]):
            with self.assertRaises(ValueError):expected(plan)
        with self.assertRaises(ValueError):review([[1]],[[[[0,0,True]]]])
    def test_real_cli_approval_pin(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'plan.json';p.write_bytes(b'[[1,null,3]]')
            q=Path(d)/'geometry.json';q.write_text(json.dumps(expected([[1,None,3]])))
            with patch('builtins.print'):
                self.assertEqual(main([str(p),str(q),'--require-approved-sha256','0'*64]),2)
                self.assertEqual(main([str(p),str(q),'--require-approved-sha256',hashlib.sha256(p.read_bytes()).hexdigest()]),0)

import json
from pathlib import Path
import unittest
from svg_visual_state_gate import plan,svg
class GateTest(unittest.TestCase):
    def test_explicit_state_validation(self):
        state={"id":"hover","width":280,"height":160,"target":"swatch","pointer":[40,40],"sample":[50,40]}
        self.assertEqual(plan([state]),[state])
        with self.assertRaises(ValueError):plan([state,state])
        with self.assertRaises(ValueError):plan([{**state,"sample":[280,40]}])
        with self.assertRaises(ValueError):plan([{**state,"width":True}])
        self.assertEqual(svg(b'<svg xmlns="http://www.w3.org/2000/svg"/>'),'<svg xmlns="http://www.w3.org/2000/svg"/>')
        with self.assertRaises(ValueError):svg(b'<html/>')
    def test_native_pair_results(self):
        rows=json.loads(Path("svg-visual-state-observed.json").read_text())
        self.assertEqual(len(rows),8)
        self.assertEqual({(x["id"],x["variant"],len(x["receipt"]["differences"])) for x in rows if not x["receipt"]["matched"]},
                         {("nested","minified",2),("range","minified",2)})
        for r in rows:
            self.assertEqual(r["receipt"]["approved_states"],4)
            self.assertEqual(r["receipt"]["observed_states"],4)
            self.assertEqual(len(r["approved"]),4)

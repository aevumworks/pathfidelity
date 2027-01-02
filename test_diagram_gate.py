import json,unittest
from pathlib import Path
from diagram_gate import run
class DiagramGateTest(unittest.TestCase):
 def test_actual_demo(self):
  root=Path(__file__).parent; plan=json.loads((root/"diagram-gate-demo/manifest.json").read_text())
  status,rows=run(root,plan)
  self.assertEqual(status,1);self.assertEqual([x["status"] for x in rows],[0,1,0,1])
  plan[0]["sha256"]="0"*64
  self.assertEqual(run(root,plan)[0],2)
  self.assertEqual(run(root,plan)[1][2]["status"],0)

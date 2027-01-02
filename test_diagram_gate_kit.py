import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from build_diagram_gate import build,MANIFEST

class KitTest(unittest.TestCase):
    def test_fixed_bytes_and_isolated_cli(self):
        root=Path(__file__).resolve().parent
        data=build(root)
        self.assertEqual(data,build(root))
        self.assertEqual(data,(root/"diagram-gate-kit.zip").read_bytes())
        with tempfile.TemporaryDirectory() as d:
            path=Path(d);kit=path/"kit.zip";kit.write_bytes(data)
            with ZipFile(kit) as z:z.extractall(path/"extracted")
            extracted=path/"extracted";app=extracted/"diagram-gate.pyz"
            args=[sys.executable,"-S","-B",str(app),str(extracted),"diagram-gate-demo/manifest.json","--manifest-sha256",MANIFEST]
            result=subprocess.run(args,cwd=path,capture_output=True,text=True,timeout=15)
            self.assertEqual(result.returncode,1,result.stderr)
            self.assertEqual([x["status"] for x in json.loads(result.stdout)["checks"]],[0,1,0,1])
            # A modified file with the same name must be unavailable;
            # independent other rows remain evaluated.
            (extracted/"class-title-demo/correct.svg").write_bytes(b"<svg/>")
            result=subprocess.run(args,cwd=path,capture_output=True,text=True,timeout=15)
            self.assertEqual(result.returncode,2,result.stderr)
            self.assertEqual([x["status"] for x in json.loads(result.stdout)["checks"]],[0,1,2,1])

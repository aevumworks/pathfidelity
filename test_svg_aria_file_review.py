import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from svg_aria_file_review import compare

SOURCE=Path(__file__).with_name("svg-aria-source.svg").read_bytes()
PIN=hashlib.sha256(SOURCE).hexdigest()


class SVGFileTests(unittest.TestCase):
    def test_actual_file_cli(self):
        variants=[
            (SOURCE,0),
            (SOURCE.replace(b'id="suffix"',b'id="next"').replace(b'title suffix',b'title next'),0),
            (SOURCE.replace(b'title suffix',b'suffix title'),1),
            (SOURCE.replace(b'id="detail"',b'id="other"'),1),
            (SOURCE.replace(b' role="img"',b''),1),
            (SOURCE.replace(b'id="detail"',b'id="title"'),2),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"已批准 文件.svg",Path(tmp)/"交付 图.svg"
            a.write_bytes(SOURCE)
            for raw,want in variants:
                b.write_bytes(raw)
                cmd=[sys.executable,"-S","-B","svg_aria_file_review.py",str(a),str(b),"--require-approved-sha256",PIN]
                r=subprocess.run(cmd,capture_output=True,timeout=15)
                self.assertEqual(r.returncode,want,r.stderr)
                self.assertEqual(a.read_bytes(),SOURCE)
                self.assertEqual(b.read_bytes(),raw)
                if want<2:self.assertEqual(json.loads(r.stdout)["matched"],want==0)
            cmd[-1]="0"*64
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)

    def test_incomplete_baseline_unavailable(self):
        for bad in (SOURCE.replace(b'id="title"',b'id="other"'),SOURCE.replace(b' role="img"',b'')):
            with self.assertRaises(ValueError):compare(bad,SOURCE,hashlib.sha256(bad).hexdigest())


if __name__=="__main__":
    unittest.main()

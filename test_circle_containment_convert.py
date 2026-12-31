import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from circle_containment_convert import ceil_sqrt_fraction, propose
from circle_containment_receipt import review

ROOT=Path(__file__).resolve().parent
try:
    import cv2,numpy
    NATIVE=True
except ImportError:
    NATIVE=False

class CircleConvertTest(unittest.TestCase):
    def test_ceiling(self):
        for n in range(100):
            for d in (1,3,11,100):
                r=ceil_sqrt_fraction(Fraction(n,d))
                self.assertGreaterEqual(r*r*d,n)
                if r:self.assertLess((r-1)**2*d,n)
    def test_degenerate(self):
        self.assertEqual(propose([["3/7","-2"],["3/7","-2"]]),{"center":["3/7","-2"],"radius":"0"})
        with self.assertRaises(ValueError):propose([["1e999999","0"]])
    @unittest.skipUnless(NATIVE,"OpenCV optional")
    def test_original_and_translated(self):
        rows=json.loads((ROOT/"circle-containment-observed.json").read_text())["cases"]
        for row in rows:
            if row["method"]!="raw":continue
            points=row["points"]
            for offset in (0,10**25,-10**25):
                translated=[[str(Fraction(x)+offset),str(Fraction(y)-offset)] for x,y in points]
                out=propose(translated)
                self.assertTrue(review(translated,out)["match"])
    @unittest.skipUnless(NATIVE,"OpenCV optional")
    def test_native_candidate_underestimation(self):
        from unittest.mock import patch
        points=[["0","0"],["1","0"],["0","1"]]
        with patch("cv2.minEnclosingCircle",return_value=((0.,0.),0.)):
            out=propose(points)
        self.assertEqual(out,{"center":["0","0"],"radius":"1"})
    def test_cli_pin(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"points.json"
            path.write_text('[["2","3"]]')
            pin=hashlib.sha256(path.read_bytes()).hexdigest()
            for digest,code in ((pin,0),("0"*64,2)):
                r=subprocess.run([sys.executable,"-S","-B",str(ROOT/"circle_containment_convert.py"),str(path),"--require-points-sha256",digest],capture_output=True)
                self.assertEqual(r.returncode,code,r.stderr)

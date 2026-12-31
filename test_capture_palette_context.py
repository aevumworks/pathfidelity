import subprocess,sys,tempfile,unittest
from pathlib import Path
from capture_palette_context import qualify
from palette_context_receipt import read,parse_json

ROOT=Path(__file__).resolve().parent
D=ROOT/"examples/palette-context"
PIN="7b2c9ea6204e21930e384b3ac3e00de2c0db178abf8cbe4fdc0b90631d363d63"
class CaptureTests(unittest.TestCase):
    def test_qualify(self):
        plan=parse_json(read(D/"plan.json"))
        raw=read(D/"asset.svg")
        qualify(plan,raw)
        with self.assertRaises(ValueError):
            qualify(plan,raw.replace(b'width="64"',b'width="4"'))
        with self.assertRaises(ValueError):
            qualify(plan,raw.replace(b"</svg>",b"<text>outside scope</text></svg>"))
        with self.assertRaises(ValueError):
            qualify(plan,raw.replace(b'height="24"',b'height="4096"').replace(b'width="64"',b'width="4096"'))
    def test_early_invalid_plan_and_mode(self):
        with tempfile.TemporaryDirectory(prefix="交付 capture ") as tmp:
            p=Path(tmp)/"nonexistent.svg"
            cmd=[sys.executable,"-S","-B",str(ROOT/"capture_palette_context.py"),str(D/"plan.json"),str(p)]
            for args in (["--require-plan-sha256","0"*64],["--require-plan-sha256",PIN,"--observed-only"]):
                result=subprocess.run(cmd+args,capture_output=True)
                self.assertEqual(result.returncode,2)
                self.assertEqual(result.stdout,b"")

    def test_pinned_native_trial(self):
        from palette_context_receipt import sha
        raw=read(ROOT/"palette-capture-trial-observed.json")
        self.assertEqual(sha(raw),"dace56377a798b42c238f67471176c8c309a9092378f36f0306ae7085e79a0fd")
        trial=parse_json(raw)
        self.assertEqual(len(trial),10)
        for name,expected in (("asset",0),("preserve-ids",0),("default",1),("flat-control",1)):
            for renderer in ("inkscape","resvg"):
                row=trial[name+"/"+renderer]
                self.assertEqual(row["capture_exit"],expected)
                self.assertEqual(row["receipt_exit"],expected)
                self.assertEqual(row["receipt"]["matched"],not expected)
        self.assertEqual(trial["both-asset"]["renderer_matches"],{"inkscape":True,"resvg":True})
        self.assertEqual(trial["both-flat-control"]["renderer_matches"],{"inkscape":False,"resvg":False})

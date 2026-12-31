import copy,hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from palette_context_receipt import read,parse_json,review,resolved_inputs,sha

ROOT=Path(__file__).resolve().parent
D=ROOT/"examples/palette-context"
PLAN=read(D/"plan.json")
PIN="7b2c9ea6204e21930e384b3ac3e00de2c0db178abf8cbe4fdc0b90631d363d63"
CAPTURE="cc57d8ab58f7d00afcc55ee1a54f7143315d677e1b49a75128da2246373ae98c"

class PaletteTests(unittest.TestCase):
    def setUp(self):
        self.plan=parse_json(PLAN)
        self.raw=read(D/"asset.svg")
        self.capture=parse_json(read(ROOT/"palette-context-observed.json"))
        self.observed=self.capture["asset/inkscape"]["observed"]

    def test_pinned_captures(self):
        self.assertEqual(sha(PLAN),PIN)
        self.assertEqual(sha(read(ROOT/"palette-context-observed.json")),CAPTURE)
        for label,entry in self.capture.items():
            name=label.split("/")[0]
            raw=read(D/(name+".svg"))
            r=review(self.plan,raw,entry["observed"])
            self.assertEqual(r,entry["receipt"])
            self.assertEqual(r["matched"],name in ("asset","preserve-ids"))
            if name=="flat-control":self.assertEqual(len(r["wrong_samples"]),6)
            if name=="default":self.assertEqual(r["missing_or_wrong_context_ids"],["palette-gradient","palette-ink"])

    def test_same_asset_base_and_derived_bytes(self):
        wrong,inputs=resolved_inputs(self.plan,self.raw)
        self.assertEqual(wrong,[])
        self.assertEqual(len({sha(x) for x in inputs.values()}),4)
        bad=copy.deepcopy(self.observed)
        bad["states"]["p11"]["input_sha256"]=sha(inputs["p00"])
        self.assertEqual(review(self.plan,self.raw,bad)["wrong_derived_input_states"],["p11"])
        self.assertFalse(review(self.plan,self.raw+b" ",self.observed)["asset_digest_matches"])

    def test_roster_and_samples(self):
        bad=copy.deepcopy(self.observed)
        del bad["states"]["p01"]
        del bad["states"]["p00"]["samples"]["ink-a"]
        bad["states"]["p00"]["samples"]["extra"]=[1,2,3,255]
        self.assertEqual(review(self.plan,self.raw,bad)["missing_states"],["p01"])
        self.assertEqual(review(self.plan,self.raw,bad)["wrong_samples"],[["p00","extra"],["p00","ink-a"]])
        bad=copy.deepcopy(self.observed)
        bad["states"]["p00"]["samples"]["ink-a"][-1]=254
        self.assertFalse(review(self.plan,self.raw,bad)["matched"])

    def test_malformed(self):
        bad=copy.deepcopy(self.plan);bad["states"]["p11"]["colors"]=bad["states"]["p00"]["colors"]
        with self.assertRaises(ValueError):resolved_inputs(bad,self.raw)
        wrong,inputs=resolved_inputs(self.plan,self.raw.replace(b"</svg>",b'<g id="palette-ink"/></svg>'))
        self.assertEqual(wrong,["palette-ink"])
        self.assertEqual(inputs,{})
        with self.assertRaises(ValueError):parse_json(b'{"states":{},"states":{}}')

    def test_cli(self):
        with tempfile.TemporaryDirectory(prefix="调色 context ") as tmp:
            observed=Path(tmp)/"观察.json"
            observed.write_text(json.dumps(self.observed),encoding="utf-8")
            cli=[sys.executable,"-S","-B",str(ROOT/"palette_context_receipt.py"),str(D/"plan.json"),
                 str(D/"asset.svg"),str(observed),"--require-plan-sha256"]
            self.assertEqual(subprocess.run(cli+[PIN],capture_output=True).returncode,0)
            self.assertEqual(subprocess.run(cli+["0"*64],capture_output=True).returncode,2)
            bad=copy.deepcopy(self.observed);del bad["states"]["p11"]
            observed.write_text(json.dumps(bad),encoding="utf-8")
            self.assertEqual(subprocess.run(cli+[PIN],capture_output=True).returncode,1)

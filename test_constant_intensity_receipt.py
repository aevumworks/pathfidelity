import hashlib,json,random,unittest
from pathlib import Path
from constant_intensity_receipt import expected_level
ROOT=Path(__file__).resolve().parent
class ConstantTests(unittest.TestCase):
    def test_pinned_native_captures(self):
        for version,pin in [('2374','654a70fcc72633c70ecf68042d3917948a11be1bc6d927c002661293250733a9'),('2390','6df42414ab14ff35f4346f1dbe054b16db79bb8a25499c9c52975c199161e210')]:
            raw=(ROOT/f'constant-intensity-{version}-observed.json').read_bytes();self.assertEqual(hashlib.sha256(raw).hexdigest(),pin)
            rows=json.loads(raw)['rows'];self.assertEqual(len(rows),88)
            self.assertEqual(sum(not r['native']['accepted'] for r in rows),48)
            self.assertEqual(sum(r['native']['different_pixels'] for r in rows),720)
            self.assertTrue(all(r['control']['accepted'] for r in rows))
    def test_exact_code_contract(self):
        rng=random.Random(4231)
        for bitdepth in (8,16):
            upper=(1<<bitdepth)-1
            for _ in range(500):
                value=rng.randint(-200000,200000)
                expected=0 if value<0 else upper if value>upper else value
                self.assertEqual(expected_level(value,bitdepth),expected)
            self.assertEqual(expected_level(2.75,bitdepth),2)
            self.assertEqual(expected_level(-0.5,bitdepth),0)
            self.assertEqual(expected_level(upper+0.25,bitdepth),upper)
        for value in (float('nan'),float('inf'),True,'10'):
            with self.assertRaises(ValueError):expected_level(value,8)
if __name__=='__main__':unittest.main()

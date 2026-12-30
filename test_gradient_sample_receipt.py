import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from gradient_sample_receipt import compare,expected
PLAN={'start':'#000000','end':'#FFFFFF','t':'1/2','color_interpolation':'linearRGB','tolerance':2}

class GradientSample(unittest.TestCase):
    def test_reference_and_scope(self):
        self.assertEqual(expected(PLAN),[188,188,188])
        self.assertEqual(expected({**PLAN,'color_interpolation':'sRGB'}),[128,128,128])
        self.assertEqual(expected({**PLAN,'t':'0'}),[0,0,0])
        self.assertEqual(expected({**PLAN,'t':'1'}),[255,255,255])
        self.assertTrue(compare(PLAN,[187,188,189,255])['matched'])
        self.assertFalse(compare(PLAN,[128,128,128,255])['matched'])
        for p in ({**PLAN,'t':'2/1'},{**PLAN,'color_interpolation':'auto'},{**PLAN,'tolerance':True}):
            with self.assertRaises(ValueError):expected(p)
        with self.assertRaises(ValueError):compare(PLAN,[188,188,188,128])
    def test_captured_cases_and_cli(self):
        stored=json.loads(Path('gradient-sample-observed.json').read_text())
        self.assertEqual(len(stored['cases']),6);self.assertEqual(stored['matched'],3)
        for c in stored['cases']:
            r=compare({'start':c['start'],'end':c['end'],'t':'1/2','color_interpolation':c['mode'],'tolerance':2},c['observed_rgb']+[255])
            self.assertEqual(r['matched'],c['matched']);self.assertEqual(r['expected_rgb'],c['expected_rgb'])
        with tempfile.TemporaryDirectory(prefix='色彩 review ') as td:
            p=Path(td);a=p/'plan.json';b=p/'capture.json';a.write_text(json.dumps(PLAN));pin=hashlib.sha256(a.read_bytes()).hexdigest()
            args=[sys.executable,'-S','-B','gradient_sample_receipt.py',str(a),str(b),'--require-plan-sha256',pin]
            for data,rc in [([188,188,188,255],0),([128,128,128,255],1),([188,188,188,0],2)]:
                b.write_text(json.dumps(data));self.assertEqual(subprocess.run(args,capture_output=True).returncode,rc)
            self.assertEqual(subprocess.run(args[:-1]+['0'*64],capture_output=True).returncode,2)
if __name__=='__main__':unittest.main()

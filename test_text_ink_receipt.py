import hashlib
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from text_ink_receipt import scan, review

ROOT = Path(__file__).resolve().parent


class InkTests(unittest.TestCase):
    def test_seeded_independent_pixel_oracle(self):
        rng = random.Random(814)
        for _ in range(400):
            w, h = rng.randrange(3,45), rng.randrange(3,30)
            raw = bytes(rng.choice([0]*20+[1,255]) for _ in range(w*h))
            ink = [(i%w,i//w) for i,b in enumerate(raw) if b]
            expected = [min(x for x,y in ink),min(y for x,y in ink),max(x for x,y in ink)+1,max(y for x,y in ink)+1] if ink else None
            self.assertEqual(scan(raw,w,h), expected)

    def test_lost_ink_count_exact_with_corner_overlap(self):
        rng=random.Random(815)
        for _ in range(400):
            w,h=rng.randrange(4,45),rng.randrange(4,30)
            raw=bytearray(w*h)
            for y in range(1,h-1):
                for x in range(1,w-1):
                    raw[y*w+x]=rng.choice([0]*5+[1,255])
            raw[w+1]=1
            l,r=sorted(rng.sample(range(w+1),2))
            t,b=sorted(rng.sample(range(h+1),2))
            box=[l,t,r,b]
            all_ink=[(i%w,i//w) for i,v in enumerate(raw) if v]
            outside=sum(not(l<=x<r and t<=y<b) for x,y in all_ink)
            got=review(bytes(raw),w,h,box)
            self.assertEqual(got['ink_pixels'],len(all_ink))
            self.assertEqual(got['outside_ink_pixels'],outside)
            self.assertEqual(got['retained_ink_pixels'],len(all_ink)-outside)
            self.assertEqual(got['accepted'],outside==0)

    def test_half_open_and_low_coverage(self):
        raw = bytearray(10*10)
        raw[3*10+4] = 255; raw[5*10+6] = 1
        self.assertTrue(review(bytes(raw),10,10,[4,3,7,6])['accepted'])
        self.assertEqual(review(bytes(raw),10,10,[5,4,6,5])['overflow_ltrb'],[1,1,1,1])
        for raw,w,h,box in [(bytes(100),10,10,[0,0,10,10]),(bytes([1])+bytes(99),10,10,[0,0,10,10]),
                            (bytes(99),10,10,[0,0,10,10]),(bytes(100),10,10,[1,1,0,3]),(bytes(100),True,10,[0,0,1,3])]:
            with self.assertRaises(ValueError): review(raw,w,h,box)

    @unittest.skipUnless(importlib.util.find_spec('PIL'), 'optional PNG decoder')
    def test_actual_png_cli(self):
        from PIL import Image
        with tempfile.TemporaryDirectory(prefix='文字 ink ') as temp:
            folder=Path(temp); approved=folder/'approved.json'; png=folder/'observed.png'
            approved.write_bytes(b'{"width":10,"height":10,"box":[3,3,7,7]}')
            pin=hashlib.sha256(approved.read_bytes()).hexdigest()
            controls=[('L',[(3,3,1),(6,6,255)],pin,0),('L',[(7,6,1)],pin,1),('L',[(0,3,1)],pin,2),
                      ('L',[],pin,2),('L',[(3,3,1)],'0'*64,2),('RGB',[],pin,2)]
            for mode,points,testpin,status in controls:
                image=Image.new(mode,(10,10))
                for x,y,v in points:image.putpixel((x,y),v)
                image.save(png)
                before=approved.read_bytes(),png.read_bytes()
                r=subprocess.run([sys.executable,'-B',str(ROOT/'text_ink_receipt.py'),str(approved),str(png),'--require-approved-sha256',testpin],capture_output=True,timeout=15)
                self.assertEqual(r.returncode,status,r.stderr)
                self.assertEqual((approved.read_bytes(),png.read_bytes()),before)
                report=json.loads(r.stdout)
                if status==1:self.assertEqual(report['overflow_ltrb'],[0,0,1,0])
                if status==2:self.assertEqual(report,{'status':'unavailable'})

    @unittest.skipUnless(importlib.util.find_spec('PIL'), 'optional PNG decoder')
    def test_real_rendered_pngs(self):
        from text_ink_receipt import verify
        folder=ROOT/'examples'/'text-ink'
        pin='f771c7cea79b4164db2814a4e86a0cae79b1c1e2d0db457ee632e8191fb582c8'
        for name,delta,pixelhash in [('antialiased.png',0,'d1ab78b42f065a14d200fc529785360f46e452ea4df5511594d65fc43bfdb373'),
                                     ('monochrome.png',2,'b0628d4dfcfe712f37e100dd869fe732b372272e97b4913402d146417c78dc8f')]:
            report=verify(folder/'approved.json',folder/name,pin)
            self.assertEqual(report['overflow_ltrb'],[0,0,delta,0])
            self.assertEqual(report['accepted'],delta==0)
            self.assertEqual(report['pixels_sha256'],pixelhash)
            if name=='monochrome.png':
                self.assertEqual((report['ink_pixels'],report['retained_ink_pixels'],report['outside_ink_pixels']),(68,62,6))

    def test_pinned_captures(self):
        for version,pin,bad in [('1130','11d60a014a758eaae28c22b8cf4b54971b3fd5861132809c7cfb41ee89e12561',0),
                                ('1300','49e5acf7f43cd0bd59e4ba2c6c45ed417edb659a5567ef0046fe59b6a19514be',16)]:
            raw=(ROOT/f'text-ink-{version}-captured.json').read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(),pin)
            rows=json.loads(raw)['records']; self.assertEqual(len(rows),192)
            self.assertEqual(sum(not r['contains'] for r in rows),bad)
            self.assertTrue(all(r['contains'] for r in rows if r['mode']=='L'))

if __name__ == '__main__': unittest.main()

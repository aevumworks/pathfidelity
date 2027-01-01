import hashlib,importlib.util,json,random,subprocess,sys,tempfile,unittest
from pathlib import Path
from text_ink_crop import crop_bytes, crop_plan

ROOT=Path(__file__).resolve().parent
PIN='f771c7cea79b4164db2814a4e86a0cae79b1c1e2d0db457ee632e8191fb582c8'

class CropTests(unittest.TestCase):
    def test_seeded_independent_exact_pixel_mapping(self):
        rng=random.Random(413)
        for _ in range(400):
            w,h=rng.randrange(12,40),rng.randrange(12,40)
            coords={(rng.randrange(3,w-3),rng.randrange(3,h-3)):rng.choice([1,223,255]) for _ in range(20)}
            raw=bytes(coords.get((x,y),0) for y in range(h) for x in range(w))
            box=[4,4,w-4,h-4];pad=rng.choice([1,2])
            result,output=crop_bytes(raw,w,h,box,pad)
            x0,y0,x1,y1=result['crop_box'];cw,ch=result['size']
            expected=bytes(coords.get((x+x0,y+y0),0) for y in range(ch) for x in range(cw))
            self.assertEqual(output,expected)
            self.assertEqual(sum(v!=0 for v in output),len(coords))
            self.assertEqual([x1-x0,y1-y0],[cw,ch])
            self.assertTrue(all(x0+pad<=x<x1-pad and y0+pad<=y<y1-pad for x,y in coords))
            self.assertEqual(result['translated_declared'],[box[0]-x0,box[1]-y0,box[2]-x0,box[3]-y0])

    def test_no_unapproved_extension(self):
        raw=bytearray(100);raw[11]=1
        for box,pad in [([1,1,8,8],2),([1,1,8,8],0),([0,0,8,8],1),([1,1,8,8],True)]:
            with self.assertRaises(ValueError):crop_plan(bytes(raw),10,10,box,pad)

    @unittest.skipUnless(importlib.util.find_spec('PIL'),'optional PNG decoder')
    def test_actual_cli_outputs_no_overwrites(self):
        from PIL import Image
        with tempfile.TemporaryDirectory(prefix='裁剪 crop ') as temp:
            root=Path(temp);source=ROOT/'examples'/'text-ink';plan=source/'approved.json';out=root/'output.png'
            for name,expanded in [('antialiased.png',False),('monochrome.png',True)]:
                png=source/name;before=png.read_bytes(),plan.read_bytes()
                cmd=[sys.executable,'-B',str(ROOT/'text_ink_crop.py'),str(plan),str(png),'--require-approved-sha256',PIN,'--padding','2','--out',str(out)]
                run=subprocess.run(cmd,capture_output=True,timeout=15)
                self.assertEqual(run.returncode,0,run.stderr);report=json.loads(run.stdout)
                self.assertEqual(report['expanded_for_ink'],expanded)
                self.assertEqual(report['size'],[31 if expanded else 29,12])
                with Image.open(out) as image, Image.open(png) as original:
                    self.assertEqual(image.tobytes(),original.crop(report['crop_box']).tobytes())
                    self.assertEqual(sum(image.histogram()[1:]),sum(original.histogram()[1:]))
                saved=out.read_bytes(); self.assertEqual(hashlib.sha256(saved).hexdigest(),report['output_sha256'])
                self.assertEqual(subprocess.run(cmd,capture_output=True,timeout=15).returncode,2)
                self.assertEqual(out.read_bytes(),saved)
                for flag,value in [('--out',str(png)),('--require-approved-sha256','0'*64)]:
                    changed=cmd.copy();changed[changed.index(flag)+1]=value
                    self.assertEqual(subprocess.run(changed,capture_output=True,timeout=15).returncode,2)
                self.assertEqual((png.read_bytes(),plan.read_bytes()),before)
                self.assertEqual(list(root.iterdir()),[out]);out.unlink()

if __name__=='__main__':unittest.main()

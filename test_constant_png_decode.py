import binascii,hashlib,json,struct,subprocess,sys,unittest,zlib
from pathlib import Path
from constant_intensity_receipt import decoded_stats,review
ROOT=Path(__file__).resolve().parent
DEMO=ROOT/'examples/constant-intensity-demo'

def chunk(kind,data):
    return struct.pack('>I',len(data))+kind+data+struct.pack('>I',binascii.crc32(kind+data)&0xffffffff)

def fixture(rows,depth,filter_type):
    bpp=depth//8;encoded=[];prev=bytes(len(rows[0])*bpp)
    for values in rows:
        row=b''.join(v.to_bytes(bpp,'big') for v in values);f=[]
        for i,v in enumerate(row):
            a=row[i-bpp] if i>=bpp else 0;b=prev[i];c=prev[i-bpp] if i>=bpp else 0
            candidates=(a,b,c);ideal=a+b-c
            paeth=min(candidates,key=lambda x:abs(ideal-x))
            pred=(0,a,b,(a+b)//2,paeth)[filter_type]
            f.append((v-pred)%256)
        encoded.append(bytes([filter_type,*f]));prev=row
    data=zlib.compress(b''.join(encoded));n=len(data)//2
    header=struct.pack('>IIBBBBB',len(rows[0]),len(rows),depth,0,0,0,0)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',data[:n])+chunk(b'IDAT',data[n:])+chunk(b'IEND',b'')

class DecodeTests(unittest.TestCase):
    def test_all_standard_grayscale_filters(self):
        for depth in (8,16):
            hi=(1<<depth)-1;rows=[[0,hi,3,hi],[hi,2,0,3],[3,0,hi,3]]
            flat=sum(rows,[]);target=3
            for f in range(5):
                raw=fixture(rows,depth,f)
                self.assertEqual(decoded_stats(raw,target),(4,3,depth,0,hi,sum(v!=target for v in flat)))
                self.assertFalse(review(raw,4,3,depth,target)['accepted'])
        # A valid 8-bit file checked against a different target depth is different.
        self.assertEqual(review(fixture([[1,2]],8,0),2,1,16,70000)['different_pixels'],2)
    def test_real_files_without_image_libraries(self):
        pins={8:('a8ee86e524438ab2881e10e8d00bfb376107941cfe236850cf27ea0a5ce9cb51','2e7e0076eaf8dd52f33ba1f127d268ccee148b95deaed8135a2fb400d054b329','4a12a11769c537911ef022ce9ef100210ac456725c28b097af9acb84b57f3d27'),
              16:('b0d362df3bb5d4a6b4577a9a4d1cca7ca7eb42c8802ada35b86a5c48ebd7a892','5928853efc2e0529835f3ef02e485f38ede7aac3d55fa758628ea1ab15b994c1','31537aa4c761b143b062c6b58f2e93d8f5af8152d0f5b73359544ae143216c27')}
        for bits in (8,16):
            plan=DEMO/f'plan-{bits}.json';raw=plan.read_bytes();pin=hashlib.sha256(raw).hexdigest();self.assertEqual(pin,pins[bits][0])
            for name,code in [('native',1),('saturated',0)]:
                image=DEMO/f'{name}-{bits}.png';before=image.read_bytes();self.assertEqual(hashlib.sha256(before).hexdigest(),pins[bits][1 if code else 2])
                run=subprocess.run([sys.executable,'-S','-B',str(ROOT/'constant_intensity_receipt.py'),str(plan),str(image),'--plan-sha256',pin],capture_output=True,timeout=10)
                self.assertEqual(run.returncode,code,run.stderr)
                r=json.loads(run.stdout);self.assertEqual(r['different_pixels'],15 if code else 0)
                self.assertEqual(r['observed_min'],(44 if bits==8 else 4464) if code else (1<<bits)-1)
                self.assertEqual((image.read_bytes(),plan.read_bytes()),(before,raw))
if __name__=='__main__':unittest.main()

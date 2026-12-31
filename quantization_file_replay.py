"""Generate real synthetic PNGs and execute the read-only file review CLI."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile
def replay():
    from PIL import Image
    from PIL import __version__ as version
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)/"颜色 审查";root.mkdir()
        source=root/"源.png"
        im=Image.new("RGB",(31,1))
        im.putdata([(12,15,20)]*17+[(252,249,244)]*11+[(250,245,148)]*3)
        im.save(source)
        octree=root/"octree.png";median=root/"median.png"
        for route,path in ((Image.Quantize.FASTOCTREE,octree),(Image.Quantize.MEDIANCUT,median)):
            im.quantize(colors=2,method=route,dither=Image.Dither.NONE).save(path)
        gray=root/"gray.png";gray_oct=root/"gray-octree.png";gray_med=root/"gray-median.png"
        g=Image.new("L",(256,1));g.putdata(list(range(256)));g.save(gray)
        g.quantize(colors=256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(gray_oct)
        g.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(gray_med)
        resized=root/"resized.png";im.resize((1,31)).save(resized)
        alpha=root/"alpha.png";im.convert("RGBA").save(alpha)
        for name,src,dst,n,flags,wrong_pin in (
            ("octree-assignment",source,octree,2,["--require-nearest"],False),
            ("median-assignment",source,median,2,["--require-nearest"],False),
            ("gray-octree-loss",gray,gray_oct,256,["--require-exact-if-fits"],False),
            ("gray-median-exact",gray,gray_med,256,["--require-exact-if-fits"],False),
            ("gray-nearest-only",gray,gray_oct,256,["--require-nearest"],False),
            ("not-applicable",source,median,2,["--require-exact-if-fits"],False),
            ("wrong-size",source,resized,2,["--require-nearest"],False),
            ("alpha-unavailable",source,alpha,3,["--require-nearest"],False),
            ("stale-pin",source,median,2,["--require-nearest"],True),
            ("budget",source,source,2,["--require-nearest"],False),
        ):
            before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,dst)}
            digest="0"*64 if wrong_pin else before[src]
            cli=Path(__file__).resolve().parent/"quantization_file_review.py"
            proc=subprocess.run([sys.executable,"-B",str(cli),str(src),str(dst),"--source-sha256",digest,"--colors",str(n),*flags],capture_output=True,text=True,timeout=10)
            if any(hashlib.sha256(p.read_bytes()).hexdigest()!=d for p,d in before.items()):raise AssertionError("input changed")
            data=json.loads(proc.stdout) if proc.stdout else None
            if data:
                if data.pop("source_sha256")!=before[src] or data.pop("output_sha256")!=before[dst]:raise AssertionError("file digest mismatch")
            rows.append({"name":name,"exit":proc.returncode,"report":data,"inputs_unchanged":True})
    return {"pillow":version,"rows":rows}
if __name__=="__main__":print(json.dumps(replay(),sort_keys=True))

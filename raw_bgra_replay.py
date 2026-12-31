"""Actual ImageMagick raw export, no renderer or OpenGL required."""
import json,subprocess,tempfile
from pathlib import Path
from raw_bgra_receipt import review

def grid():
    return bytes(v for a in range(256) for c in range(256) for v in (c,255-c,(c*37)%256,a))

def replay():
    version=subprocess.check_output(["magick","-version"],text=True).splitlines()[0]
    source=grid();rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);src=d/"src.rgba";src.write_bytes(source)
        for mode in ("Associate","Set"):
            out=d/(mode+".bgra")
            subprocess.run(["magick","-size","256x256","-depth","8","rgba:"+str(src),"-alpha",mode,"-depth","8","bgra:"+str(out)],check=True,capture_output=True)
            data=out.read_bytes()
            for policy in ("floor","nearest"):
                rows.append({"mode":mode,"policy":policy,"receipt":review(source,data,256,256,policy)})
            if mode=="Associate":
                opaque=bytearray(data);opaque[3::4]=bytes([255])*(256*256)
                rows.append({"mode":"deliberate_opaque_control","policy":"floor","receipt":review(source,bytes(opaque),256,256,"floor")})
        assert src.read_bytes()==source
        small=bytes(v for a in (0,64,128,255) for v in (255,0,100,a))
        i=d/"tiny.rgba";o=d/"tiny.bgra";i.write_bytes(small)
        subprocess.run(["magick","-size","4x1","-depth","8","rgba:"+str(i),"-alpha","Associate","-depth","8","bgra:"+str(o)],check=True,capture_output=True)
        sample={"rgba":small.hex(),"bgra":o.read_bytes().hex()}
    return {"version":version,"cases":rows,"sample":sample}
if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,separators=(",",":")))

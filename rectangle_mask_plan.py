"""Create a binary grayscale PNG from an explicit integer rectangle outline."""
import argparse,hashlib,json,struct,zlib
from pathlib import Path

def mask(size,box,width):
    if not isinstance(size,list) or len(size)!=2 or any(type(v) is not int or not 1<=v<=4096 for v in size):
        raise ValueError("invalid image size")
    w,h=size
    if w*h>4_000_000 or not isinstance(box,list) or len(box)!=4 or any(type(v) is not int for v in box):
        raise ValueError("bounded integer rectangle required")
    x0,y0,x1,y1=box
    if not (0<=x0<=x1<w and 0<=y0<=y1<h) or type(width) is not int or not 1<=width<=min(x1-x0+1,y1-y0+1):
        raise ValueError("rectangle/width outside image")
    result=bytearray(w*h)
    for y in range(y0,y1+1):
        j=y*w+x0
        if min(y-y0,y1-y)<width:
            result[j:j+x1-x0+1]=b'\xff'*(x1-x0+1)
        else:
            length=min(width,x1-x0+1)
            result[j:j+length]=b'\xff'*length
            end=y*w+x1+1
            result[end-length:end]=b'\xff'*length
    return bytes(result)

def png(size,pixels):
    w,h=size
    if len(pixels)!=w*h or set(pixels)-{0,255}:raise ValueError("binary mask expected")
    def chunk(kind,payload):
        return struct.pack(">I",len(payload))+kind+payload+struct.pack(">I",zlib.crc32(kind+payload))
    rows=b"".join(b"\0"+pixels[i*w:(i+1)*w] for i in range(h))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,0,0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b"")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    try:
        d=json.loads(a.plan.read_text(encoding="utf8"))
        if not isinstance(d,dict):raise ValueError("object required")
        pixels=mask(**d);raw=png(d["size"],pixels)
        with a.output.open("xb") as f:f.write(raw)
        print(json.dumps({"paint_pixels":pixels.count(255),"sha256":hashlib.sha256(raw).hexdigest()}));return 0
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(json.dumps({"error":str(e)}));return 2
if __name__=="__main__":raise SystemExit(main())

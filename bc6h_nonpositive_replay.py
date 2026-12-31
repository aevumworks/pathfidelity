"""Independent native decoders on valid invented single-block signed HDR textures."""
import ctypes
import hashlib
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from nonpositive_rgb_receipt import review
from PIL import Image, __version__

HEADER_SHA="134520764d96f70a27db814173616c89ad85db95fbd3328417c7a8c77e7ca189"


def block(base,delta,index):
    # One subset, transformed, 11-bit base and 9-bit signed deltas.
    # Layout from the pinned decoder's 0b00111 case.
    fields=[(7,5)]+[(v&1023,10) for v in base]
    for b,v in zip(base,delta):
        fields.extend(((v&511,9),(b>>10&1,1)))
    fields.extend([(index,3)]+[(index,4)]*15)
    value=0;pos=0
    for v,w in fields:
        value|=v<<pos;pos+=w
    assert pos==128
    return value.to_bytes(16,"little")


def dds(payload):
    # A conventional one-block 4x4 DDS DX10 BC6H signed-float texture.
    data=bytearray(148);data[:4]=b"DDS "
    for off,val in [(4,124),(8,0x81007),(12,4),(16,4),(20,16),(76,32),(80,4),(108,0x1000),(128,96),(132,3),(140,1)]:
        struct.pack_into("<I",data,off,val)
    data[84:88]=b"DX10"
    return bytes(data)+payload


def replay(header):
    if hashlib.sha256(Path(header).read_bytes()).hexdigest()!=HEADER_SHA:
        raise ValueError("unapproved reference decoder")
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        (root/"wrapper.c").write_text('#define BCDEC_IMPLEMENTATION\n#include "bcdec.h"\n',encoding="ascii")
        (root/"bcdec.h").write_bytes(Path(header).read_bytes())
        subprocess.run(["cc","-shared","-fPIC","-O2",str(root/"wrapper.c"),"-o",str(root/"reference.so")],check=True)
        fn=ctypes.CDLL(str(root/"reference.so")).bcdec_bc6h_float
        fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
        fn.restype=None
        cases=[]
        for base,delta in [((0,0,0),(-1,-1,-1)),((0,0,0),(-16,-2,-3)),((-3,-2,-1),(0,0,0)),
                           ((0,0,0),(0,0,0)),((0,0,0),(1,2,3)),((0,0,0),(-1,0,3))]:
            for index in (0,1,4,7):
                compressed=block(base,delta,index)
                data=ctypes.create_string_buffer(compressed); floats=(ctypes.c_float*48)()
                fn(data,floats,12,1)
                with Image.open(BytesIO(dds(compressed))) as im:
                    rgb=im.convert("RGB").tobytes()
                result=review(list(floats),list(rgb))
                cases.append({"base":list(base),"delta":list(delta),"index":index,
                              "reference_nonpositive":result["checked_components"],
                              "different":len(result["different_components"])})
    return {"pillow":__version__,"reference_header_sha256":HEADER_SHA,"cases":cases}


if __name__=="__main__":
    print(json.dumps(replay(sys.argv[1]),sort_keys=True))

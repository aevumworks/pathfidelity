"""Compare selected PNG sample-stream and colour-declaration byte identity.

See PNG-INVENTORY-MEMORY.md for the measured incremental-hash allocation study.
"""
import argparse
import binascii
import hashlib
import json
from pathlib import Path
import struct

SIGNATURE=b"\x89PNG\r\n\x1a\n"
COLOUR={b"gAMA",b"cHRM",b"sRGB",b"iCCP",b"cICP",b"mDCV",b"cLLI"}
SELECTED=COLOUR|{b"IHDR",b"PLTE",b"tRNS"}
MAX_BYTES=16*1024*1024

def sha(data):return hashlib.sha256(data).hexdigest()

def inventory(raw):
    if not isinstance(raw,bytes) or len(raw)>MAX_BYTES or not raw.startswith(SIGNATURE):
        raise ValueError("expected bounded PNG")
    view=memoryview(raw)
    pos=8;seen={};idat=hashlib.sha256();has_idat=False;closed_data=False;ended=False;n=0
    while pos<len(raw):
        if len(raw)-pos<12:raise ValueError("truncated chunk")
        size,kind=struct.unpack_from(">I4s",raw,pos)
        end=pos+12+size
        if end>len(raw) or n>=10000:raise ValueError("chunk extent")
        data=view[pos+8:end-4]
        if binascii.crc32(data,binascii.crc32(kind))&0xffffffff!=struct.unpack_from(">I",raw,end-4)[0]:
            raise ValueError("CRC mismatch")
        if n==0 and kind!=b"IHDR" or ended:raise ValueError("invalid chunk order")
        if kind in {b"acTL",b"fcTL",b"fdAT"}:raise ValueError("animated image outside scope")
        if kind in SELECTED:
            if kind in seen or has_idat:raise ValueError("duplicate or misplaced selected chunk")
            seen[kind]=data
            if kind==b"IHDR" and (size!=13 or not all(struct.unpack_from(">II",data))):raise ValueError("invalid header")
            if kind==b"gAMA" and (size!=4 or not struct.unpack(">I",data)[0]):raise ValueError("invalid gamma")
            if kind==b"cHRM" and size!=32:raise ValueError("invalid chromaticity")
            if kind==b"sRGB" and (size!=1 or data[0]>3):raise ValueError("invalid rendering intent")
        elif kind==b"IDAT":
            if closed_data:raise ValueError("nonconsecutive IDAT")
            idat.update(data);has_idat=True
        elif kind==b"IEND":
            if size or not has_idat:raise ValueError("invalid end")
            ended=True
        elif not kind[0]&32:raise ValueError("unknown critical chunk")
        if has_idat and kind!=b"IDAT":closed_data=True
        pos=end;n+=1
    if not ended or not seen.get(b"IHDR"):raise ValueError("missing image boundary")
    return {"header_sha256":sha(seen[b"IHDR"]),"idat_sha256":idat.hexdigest(),
            "colour":{k.decode():sha(v) for k,v in sorted(seen.items()) if k in COLOUR},
            "palette_transparency":{k.decode():sha(v) for k,v in sorted(seen.items()) if k in {b"PLTE",b"tRNS"}}}

def compare(a,b):
    x,y=inventory(a),inventory(b);names=x["colour"].keys()|y["colour"].keys()
    changed=sorted(k for k in names if x["colour"].get(k)!=y["colour"].get(k))
    return {"scope":"static_png_selected_chunk_and_compressed_sample_stream_bytes",
            "matches":x==y,"header_matches":x["header_sha256"]==y["header_sha256"],
            "compressed_idat_matches":x["idat_sha256"]==y["idat_sha256"],
            "palette_transparency_matches":x["palette_transparency"]==y["palette_transparency"],
            "colour_declarations_match":not changed,"changed_colour_chunks":changed}

def bounded(path):
    with path.open("rb") as f:return f.read(MAX_BYTES+1)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("approved",type=Path);p.add_argument("received",type=Path);a=p.parse_args()
    try:r=compare(bounded(a.approved),bounded(a.received))
    except (OSError,ValueError,struct.error):p.exit(2,"PNG colour review unavailable\n")
    print(json.dumps(r,indent=2));return int(not r["matches"])

if __name__=="__main__":raise SystemExit(main())

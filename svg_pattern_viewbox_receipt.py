"""Read-only preservation check for explicit SVG pattern coordinate declarations."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

SVG="{http://www.w3.org/2000/svg}"
KEYS=("viewBox","patternUnits","patternContentUnits","patternTransform","preserveAspectRatio","x","y","width","height","href","{http://www.w3.org/1999/xlink}href")

def inventory(raw):
    if not 0<len(raw)<=2*1024*1024:raise ValueError("byte budget")
    text=raw.decode("utf-8-sig")
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():raise ValueError("ordinary SVG only")
    root=ET.fromstring(text)
    if root.tag!=SVG+"svg":raise ValueError("SVG root required")
    result={}
    for p in root.iter(SVG+"pattern"):
        ident=p.get("id")
        if not ident or ident in result or len(ident)>256 or len(result)>=1024:raise ValueError("unique explicit pattern IDs required")
        result[ident]={k:p.get(k) for k in KEYS if p.get(k) is not None}
    return result

def review(source,after,pin):
    if hashlib.sha256(source).hexdigest()!=pin:raise ValueError("approved source pin")
    a,b=inventory(source),inventory(after)
    changes=[]
    for ident in sorted(a.keys()&b.keys()):
        diff={k:{"before":a[ident].get(k),"after":b[ident].get(k)}
              for k in KEYS if a[ident].get(k)!=b[ident].get(k)}
        if diff:changes.append({"id":ident,"attributes":diff})
    return {"matched":a==b,"missing":sorted(a.keys()-b.keys()),"extra":sorted(b.keys()-a.keys()),
            "changed":changes,"source_sha256":pin}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("candidate",type=Path)
    p.add_argument("--source-sha256",required=True);a=p.parse_args()
    def read(path):
        with path.open("rb") as f:return f.read(2*1024*1024+1)
    try:r=review(read(a.source),read(a.candidate),a.source_sha256)
    except (ValueError,OSError,ET.ParseError,TypeError):p.exit(2,"pattern declaration unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matched"])

if __name__=="__main__":raise SystemExit(main())

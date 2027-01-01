"""Read-only receipt for a named Matplotlib SVG path-glyph group."""
import re
import xml.etree.ElementTree as ET

SVG="{http://www.w3.org/2000/svg}"
XLINK="{http://www.w3.org/1999/xlink}"
_ID=re.compile(r"#[^#\s]+-([0-9a-fA-F]{1,6})\Z")

def assess_svg(data, group_id, expected):
    if not isinstance(data,bytes) or len(data)>2*1024*1024:
        raise ValueError("expected SVG bytes (at most 2 MiB)")
    if not isinstance(group_id,str) or not group_id:
        raise ValueError("explicit group ID required")
    if type(expected) is not list or not expected or len(expected)>4096 or any(type(n) is not int or not 0<=n<=0x10ffff or 0xd800<=n<=0xdfff for n in expected):
        raise ValueError("explicit nonempty Unicode scalar sequence required")
    # This is a narrow Matplotlib path convention, not arbitrary SVG rendering.
    text=data.decode("utf-8-sig")
    if "<!ENTITY" in text or re.search(r"<!DOCTYPE[^>]*\[",text):
        raise ValueError("internal DTD declarations are not supported")
    root=ET.fromstring(text)
    if root.tag!=SVG+"svg":
        raise ValueError("expected SVG root")
    nodes=[n for n in root.iter() if n.get("id")==group_id]
    if len(nodes)!=1 or nodes[0].tag!=SVG+"g":
        raise ValueError("expected exactly one named SVG group")
    by_id={}
    for n in root.iter():
        ident=n.get("id")
        if ident:
            by_id.setdefault(ident,[]).append(n)
    codes=[]
    for u in nodes[0].iter(SVG+"use"):
        ref=u.get(XLINK+"href"); modern=u.get("href")
        if modern is not None and ref is not None and modern!=ref:
            raise ValueError("conflicting glyph references")
        ref=modern if modern is not None else ref
        m=_ID.fullmatch(ref or "")
        if m is None:
            raise ValueError("unsupported path-glyph ID")
        paths=by_id.get(ref[1:],[])
        if len(paths)!=1 or paths[0].tag!=SVG+"path":
            raise ValueError("unresolved or ambiguous glyph path")
        cp=int(m.group(1),16)
        if cp>0x10ffff or 0xd800<=cp<=0xdfff:
            raise ValueError("invalid Unicode scalar in glyph ID")
        codes.append(cp)
    return {"expected_count":len(expected),"observed_count":len(codes),"observed":codes,"matches":codes==expected}


def main():
    import argparse
    import json
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg",type=Path)
    p.add_argument("--group",required=True)
    p.add_argument("--expected",required=True,help="explicit glyph scalar sequence, not TeX")
    a=p.parse_args()
    try:
        with a.svg.open("rb") as f:
            data=f.read(2*1024*1024+1)
        report=assess_svg(data,a.group,[ord(c) for c in a.expected])
    except (OSError,ValueError,ET.ParseError,UnicodeError) as exc:
        print(json.dumps({"status":"unavailable","reason":str(exc)},ensure_ascii=True))
        return 2
    print(json.dumps(report,ensure_ascii=True))
    return 0 if report["matches"] else 1

if __name__=="__main__":
    raise SystemExit(main())

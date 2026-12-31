"""Exact closed linear SVG contour acceptance for a narrow nested-matrix profile."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from affine_path import flatten, parse_list
from pathsyntax import parse

NS = "{http://www.w3.org/2000/svg}"
MAX_BYTES = 128 * 1024


def expected(raw):
    if not isinstance(raw,bytes) or len(raw)>MAX_BYTES:
        raise ValueError("SVG budget")
    text=raw.decode("utf-8","strict")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b",text,re.I):
        raise ValueError("no document declarations")
    root=ET.fromstring(text)
    if root.tag!=NS+"svg" or root.attrib:
        raise ValueError("plain SVG root only, no viewport transforms")
    stack=[(root,[])]
    contours=[]
    nodes=0
    while stack:
        node,ancestors=stack.pop()
        nodes+=1
        if nodes>1024 or len(ancestors)>16:
            raise ValueError("SVG scope budget")
        name=node.tag
        allowed={"transform"} if name==NS+"g" else {"transform","d"} if name==NS+"path" else set()
        if name not in (NS+"svg",NS+"g",NS+"path") or set(node.attrib)-allowed or (node.text or "").strip() or (node.tail or "").strip():
            raise ValueError("only plain nested groups and closed linear paths")
        transforms=ancestors
        if "transform" in node.attrib:
            s=node.attrib["transform"]
            if not s.strip().startswith("matrix(") or len(parse_list(s))!=1:
                raise ValueError("one literal matrix per element")
            transforms=ancestors+[s]
        if name==NS+"path":
            if len(node) or "d" not in node.attrib:
                raise ValueError("literal path required")
            rings=parse(flatten(node.attrib["d"],transforms)["path"])
            for ring in rings:
                contours.append(tuple(ring))
                if sum(map(len,contours))>4096:
                    raise ValueError("vertex budget")
        else:
            if name==NS+"svg" and node is not root:
                raise ValueError("nested viewport outside scope")
            stack.extend((child,transforms) for child in reversed(node))
    if not contours:
        raise ValueError("nonempty contour roster required")
    return tuple(contours)


def observed(raw):
    from fontTools.svgLib.path import SVGPath
    from fontTools.pens.recordingPen import RecordingPen
    pen=RecordingPen()
    SVGPath.fromstring(raw.decode("utf-8","strict")).draw(pen)
    rings=[]
    ring=None
    for op,points in pen.value:
        if op in ("moveTo","lineTo"):
            if len(points)!=1 or len(points[0])!=2:
                raise ValueError("unsupported pen arity")
            pt=tuple(F(x) for x in points[0])
            if op=="moveTo":
                if ring is not None:
                    raise ValueError("open contour")
                ring=[pt]
            elif ring is None:
                raise ValueError("line outside contour")
            else:
                ring.append(pt)
        elif op=="closePath" and not points and ring is not None:
            # Native pen may explicitly return to the start before close.
            if ring[-1]==ring[0]:
                ring.pop()
            rings.append(tuple(ring))
            ring=None
        else:
            raise ValueError("unsupported pen command")
    if ring is not None:
        raise ValueError("open contour")
    return tuple(rings)


def review(raw, tolerance=F(0)):
    if not isinstance(tolerance,F) or not 0<=tolerance<=1:
        raise ValueError("explicit coordinate tolerance from 0 to 1")
    want=expected(raw)
    got=observed(raw)
    structure=tuple(map(len,want))==tuple(map(len,got))
    maximum=max((abs(x-y) for a,b in zip(want,got) for p,q in zip(a,b)
                 for x,y in zip(p,q)),default=F(0)) if structure else None
    return {"matched":structure and maximum<=tolerance,"structure_matches":structure,
            "expected_contours":len(want),"observed_contours":len(got),
            "max_coordinate_error":str(maximum) if maximum is not None else None,
            "tolerance":str(tolerance)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg",type=Path);p.add_argument("--tolerance",default="0")
    p.add_argument("--require-source-sha256",required=True)
    a=p.parse_args()
    try:
        with a.svg.open("rb") as f:raw=f.read(MAX_BYTES+1)
        if hashlib.sha256(raw).hexdigest()!=a.require_source_sha256 or len(a.tolerance)>32:
            raise ValueError("source pin or tolerance")
        result=review(raw,F(a.tolerance))
    except (OSError,ValueError,ImportError,ET.ParseError,ZeroDivisionError,TypeError):
        print(json.dumps({"status":"unavailable"}));return 2
    print(json.dumps(result,sort_keys=True));return int(not result["matched"])


if __name__=="__main__":
    raise SystemExit(main())

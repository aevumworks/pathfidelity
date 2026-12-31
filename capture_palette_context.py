"""Capture and check a trusted local SVG against an independently approved palette plan."""
import argparse
import json
import re
import subprocess
from xml.etree import ElementTree as ET

from palette_context_receipt import read,parse_json,sha,review,validate,parse_asset

ALLOWED_TAGS={"svg","defs","g","linearGradient","radialGradient","stop","path","rect",
              "circle","ellipse","line","polyline","polygon","use"}
SVG="{http://www.w3.org/2000/svg}"
XLINK="{http://www.w3.org/1999/xlink}href"
LOCAL_ID=re.compile(r"#[A-Za-z_][A-Za-z0-9_.-]{0,127}")
LOCAL_PAINT=re.compile(r"url\(#[A-Za-z_][A-Za-z0-9_.-]{0,127}\)")
DIMENSION=re.compile(r"[1-9][0-9]{0,3}")


def qualify(plan,raw):
    nodes,samples,_=validate(plan)
    root,_,_=parse_asset(raw,nodes)
    dimensions=[]
    for key in ("width","height"):
        text=root.get(key,"")
        if not DIMENSION.fullmatch(text) or int(text)>4096:
            raise ValueError("explicit bounded integer canvas")
        dimensions.append(int(text))
    if dimensions[0]*dimensions[1]>4_000_000:
        raise ValueError("canvas budget")
    if any(not (0<=x<dimensions[0] and 0<=y<dimensions[1]) for x,y in samples.values()):
        raise ValueError("samples must be inside canvas")
    # The supported input is a small, self-contained, trusted SVG, not any
    # document a renderer might accept. Reject unsupported content rather than
    # assuming the renderer is a security sandbox.
    for e in root.iter():
        if not isinstance(e.tag,str) or not e.tag.startswith(SVG) or e.tag[len(SVG):] not in ALLOWED_TAGS:
            raise ValueError("unsupported self-contained SVG element")
        for name,value in e.attrib.items():
            if name in ("href",XLINK):
                if not LOCAL_ID.fullmatch(value):
                    raise ValueError("local reference required")
            elif name in ("style","xml:base") or name.startswith("{") or name.lower().startswith("on"):
                raise ValueError("unsupported attribute")
            elif "url(" in value.lower() and not LOCAL_PAINT.fullmatch(value):
                raise ValueError("local paint required")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan")
    p.add_argument("asset")
    p.add_argument("--require-plan-sha256",required=True)
    p.add_argument("--renderer",choices=["inkscape","resvg","both"],default="both")
    p.add_argument("--observed-only",action="store_true",help="one renderer; output compatible with receipt CLI")
    a=p.parse_args()
    if a.observed_only and a.renderer=="both":
        p.exit(2,"observed-only requires one renderer\n")
    try:
        approved=read(a.plan)
        if sha(approved)!=a.require_plan_sha256:
            raise ValueError("approved plan digest")
        plan=parse_json(approved)
        raw=read(a.asset)
        qualify(plan,raw)
        from palette_context_replay import capture
        results={}
        for renderer in ("inkscape","resvg") if a.renderer=="both" else (a.renderer,):
            observed=capture(plan,raw,renderer)
            results[renderer]={"observed":observed,"receipt":review(plan,raw,observed)}
        matched=all(r["receipt"]["matched"] for r in results.values())
    except (ValueError,TypeError,OSError,UnicodeError,RecursionError,ET.ParseError,
            ImportError,subprocess.SubprocessError,RuntimeError,IndexError):
        p.exit(2,"palette capture unavailable\n")
    result=results[a.renderer]["observed"] if a.observed_only else {"matched":matched,"renderers":results}
    print(json.dumps(result,sort_keys=True))
    return int(not matched)


if __name__=="__main__":raise SystemExit(main())

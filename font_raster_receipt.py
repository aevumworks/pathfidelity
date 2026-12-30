"""Check selected exact glyph-run masks under a declared native renderer."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from font_advance_receipt import read


def rows(doc):
    if not isinstance(doc,dict) or set(doc)!={"renderer","size_px","runs"} or type(doc["size_px"]) is not int or not 1<=doc["size_px"]<=512:
        raise ValueError("explicit size and renderer")
    renderer=doc["renderer"]
    if not isinstance(renderer,dict) or set(renderer)!={"pillow","freetype","harfbuzz","raqm"} or any(
            not isinstance(x,str) or not 1<=len(x)<=64 for x in renderer.values()):
        raise ValueError("renderer identity")
    if not isinstance(doc["runs"],list) or not 1<=len(doc["runs"])<=256:
        raise ValueError("bounded runs")
    result={}
    for r in doc["runs"]:
        if not isinstance(r,dict) or set(r)!={"text","advance_64","size","offset","mask_sha256"}:
            raise ValueError("run declaration")
        text=r["text"]
        if not isinstance(text,str) or not 1<=len(text)<=64 or any(not 32<=ord(c)<=126 for c in text) or text in result:
            raise ValueError("unique ASCII text runs")
        if type(r["advance_64"]) is not int or not 0<=r["advance_64"]<2**31:
            raise ValueError("advance")
        for key in ("size","offset"):
            if not isinstance(r[key],list) or len(r[key])!=2 or any(type(x) is not int or abs(x)>32768 for x in r[key]):
                raise ValueError("mask geometry")
        if min(r["size"])<0 or not isinstance(r["mask_sha256"],str) or not re.fullmatch("[0-9a-f]{64}",r["mask_sha256"]):
            raise ValueError("mask evidence")
        result[text]=r
    return result


def capture(path,size,texts):
    from PIL import ImageFont,features,__version__
    import io
    if not features.check("raqm"):raise ValueError("RAQM unavailable")
    if type(size) is not int or not 1<=size<=512 or not 1<=len(texts)<=256:
        raise ValueError("bounded size and text")
    if any(not isinstance(t,str) or not 1<=len(t)<=64 or any(not 32<=ord(c)<=126 for c in t) for t in texts):
        raise ValueError("bounded ASCII text")
    with Path(path).open("rb") as f:raw=f.read(16*1024*1024+1)
    if not 0<len(raw)<=16*1024*1024:raise ValueError("font size")
    font=ImageFont.truetype(io.BytesIO(raw),size,layout_engine=ImageFont.Layout.RAQM)
    result=[]
    for t in texts:
        mask,offset=font.getmask2(t,mode="L",direction="ltr",language="en")
        result.append(dict(text=t,advance_64=round(font.getlength(t,direction="ltr",language="en")*64),
                           size=list(mask.size),offset=list(offset),mask_sha256=hashlib.sha256(bytes(mask)).hexdigest()))
    doc=dict(renderer=dict(pillow=__version__,freetype=features.version("freetype2"),
                           harfbuzz=features.version("harfbuzz"),raqm=features.version("raqm")),
             size_px=size,runs=result)
    rows(doc)
    return doc


def review(plan,observed):
    a,b=rows(plan),rows(observed)
    shared=a.keys()&b.keys()
    changed=sorted(k for k in shared if a[k]!=b[k])
    advances=not any(a[k]["advance_64"]!=b[k]["advance_64"] for k in shared) and a.keys()==b.keys()
    profile=plan["renderer"]==observed["renderer"] and plan["size_px"]==observed["size_px"]
    return dict(matches=profile and not changed and a.keys()==b.keys(),profile_matches=profile,
                advances_match=advances,changed_count=len(changed),missing_count=len(a.keys()-b.keys()),
                extra_count=len(b.keys()-a.keys()),scope="exact_ascii_mask_selected_renderer")


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("plan");p.add_argument("font")
    p.add_argument("--require-plan-sha256",required=True);a=p.parse_args()
    try:
        plan=read(a.plan,a.require_plan_sha256);texts=list(rows(plan))
        r=review(plan,capture(a.font,plan["size_px"],texts))
    except (OSError,ValueError,TypeError,KeyError,RecursionError):p.exit(2,"font raster evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["matches"])


if __name__=="__main__":raise SystemExit(main())

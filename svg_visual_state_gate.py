"""Direct offline browser receipt for selected states of two trusted local SVGs."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from svg_css_state_receipt import receipt

def read(path):
    with path.open("rb") as f:raw=f.read(2*1024*1024+1)
    if len(raw)>2*1024*1024:raise ValueError("input budget")
    return raw

def svg(raw):
    text=raw.decode("utf-8","strict")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b",text,re.I) or ET.fromstring(text).tag!="{http://www.w3.org/2000/svg}svg":
        raise ValueError("literal standalone SVG required")
    return text

def plan(rows):
    if type(rows) is not list or not 1<=len(rows)<=32:raise ValueError("explicit bounded state plan")
    seen=set()
    for r in rows:
        if type(r) is not dict or set(r)!={"id","width","height","pointer","sample","target"}:raise ValueError("state fields")
        if any(type(r[k]) is not str or not r[k] or len(r[k])>256 for k in ("id","target")) or r["id"] in seen:
            raise ValueError("state identity")
        seen.add(r["id"])
        if any(type(r[k]) is not int or not 1<=r[k]<=2048 for k in ("width","height")):raise ValueError("viewport")
        for name in ("pointer","sample"):
            p=r[name]
            if type(p) is not list or len(p)!=2 or any(type(x) is not int or not 0<=x<n for x,n in zip(p,(r["width"],r["height"]))):
                raise ValueError("point outside viewport")
    return rows

def gate(source,delivered,pin,states):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    if hashlib.sha256(source).hexdigest()!=pin:raise ValueError("approved source pin")
    states=plan(states)
    texts=[svg(x) for x in (source,delivered)]
    rosters=[[],[]]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("SVG_CHROME_PATH"))
        try:
            for idx,text in enumerate(texts):
                context=browser.new_context(java_script_enabled=False,device_scale_factor=1)
                try:
                    context.route("**/*",lambda route:route.abort())
                    page=context.new_page()
                    for r in states:
                        page.set_viewport_size({"width":r["width"],"height":r["height"]})
                        page.set_content('<!doctype html><body style="margin:0">'+text+'</body>',timeout=5000)
                        page.mouse.move(*r["pointer"])
                        sample=page.evaluate("""id=>{
                          const el=document.getElementById(id);
                          if(!el||el.namespaceURI!=='http://www.w3.org/2000/svg'||
                             [...document.querySelectorAll('[id]')].filter(x=>x.id===id).length!==1)return null;
                          return {fill:getComputedStyle(el).fill,hovered:el.matches(':hover')};
                        }""",r["target"])
                        if sample is None:raise ValueError("target unavailable")
                        shot=page.screenshot(timeout=5000,animations="disabled")
                        pixel=list(Image.open(io.BytesIO(shot)).convert("RGB").getpixel(tuple(r["sample"])))
                        rosters[idx].append({"id":r["id"],"width":r["width"],"pixel":pixel,**sample})
                finally:context.close()
        finally:browser.close()
    return {"source_sha256":pin,"delivered_sha256":hashlib.sha256(delivered).hexdigest(),
            "receipt":receipt(*rosters),"approved":rosters[0],"observed":rosters[1]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("source",type=Path);p.add_argument("delivered",type=Path);p.add_argument("plan",type=Path)
    p.add_argument("--require-source-sha256",required=True);a=p.parse_args()
    try:
        from playwright.sync_api import Error
    except ImportError:p.exit(2,"Playwright unavailable\n")
    try:r=gate(read(a.source),read(a.delivered),a.require_source_sha256,json.loads(read(a.plan)))
    except (OSError,ValueError,TypeError,ET.ParseError,ImportError,Error,RecursionError):p.exit(2,"SVG visual state evidence unavailable\n")
    print(json.dumps(r,sort_keys=True));return int(not r["receipt"]["matched"])
if __name__=="__main__":raise SystemExit(main())

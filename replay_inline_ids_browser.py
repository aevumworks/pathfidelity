"""Render scoped authored SVG fixtures individually and inside one real HTML DOM."""
import argparse
from collections import Counter
import json
from io import BytesIO
from pathlib import Path
import tempfile
import shutil
from urllib.parse import quote

POSITIONS=((10,20),(60,20))


def replay(captured):
    from PIL import Image
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    variants=captured["variants"]
    options=Options()
    browser=shutil.which("google-chrome")
    driver_path=shutil.which("chromedriver")
    if not browser or not driver_path:raise RuntimeError("native Chrome and chromedriver required")
    options.binary_location=browser
    options.add_argument("--headless")
    options.add_argument("--window-size=400,250")
    options.add_argument("--force-device-scale-factor=1")
    options.add_argument("--disable-background-networking")
    with tempfile.TemporaryDirectory() as td:
        options.add_argument("--user-data-dir="+td+"/profile")
        with webdriver.Chrome(service=Service(driver_path),options=options) as driver:
            def render(svgs,inline):
                slots=[]
                for (x,y),svg in zip(POSITIONS,svgs):
                    markup=svg if inline else '<img width="24" height="24" src="data:image/svg+xml,'+quote(svg,safe="")+'">'
                    slots.append(f'<div style="position:absolute;left:{x}px;top:{y}px;width:24px;height:24px">{markup}</div>')
                html='<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:white}svg,img{display:block}</style>'+''.join(slots)
                path=Path(td)/"fixture.html";path.write_text(html,encoding="utf-8")
                driver.get(path.as_uri())
                assert driver.execute_async_script("const done=arguments[arguments.length-1];Promise.all([...document.images].map(i=>i.decode())).then(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))),()=>done(false));")
                geometry=driver.execute_script("return [devicePixelRatio,[...document.querySelectorAll('svg,img')].map(e=>{let r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]}),[...document.querySelectorAll('[id]')].map(e=>e.id)]")
                assert geometry[:2]==[1,[[x,y,24,24] for x,y in POSITIONS]],geometry
                with Image.open(BytesIO(driver.get_screenshot_as_png())) as im:
                    im=im.convert("RGB")
                    pixels=[im.crop((x,y,x+24,y+24)).tobytes() for x,y in POSITIONS]
                return pixels,dict(sorted(Counter(geometry[2]).items()))
            original,_=render(variants["source"],False)
            assert original[0]!=original[1]
            def differences(a,b):return sum(a[i:i+3]!=b[i:i+3] for i in range(0,len(a),3))
            rows=[]
            for name,svgs in variants.items():
                for inline in (False,True):
                    pixels,ids=render(svgs,inline)
                    rows.append({"variant":name,"inline":inline,"id_counts":ids,
                                 "changed_pixels":[differences(p,r) for p,r in zip(pixels,original)]})
            # Moving an otherwise identical gradient across the screenshot can
            # change decoded RGB samples. Render source controls at each exact
            # destination position rather than reusing/reversing a crop.
            swapped_reference,_=render(list(reversed(variants["source"])),False)
            repeated_reference,_=render([variants["source"][0]]*2,False)
            red=variants["explicit_prefix"][0]
            independent_red=red.replace("light-badge__a","second-badge__a")
            for name,svgs,reference in (
                ("swapped_default",list(reversed(variants["default_prefix"])),swapped_reference),
                ("repeated_explicit_identical",[red]*2,repeated_reference),
                ("repeated_unique_identical",[red,independent_red],repeated_reference)):
                for inline in (False,True):
                    pixels,ids=render(svgs,inline)
                    rows.append({"variant":name,"inline":inline,"id_counts":ids,
                                 "changed_pixels":[differences(p,r) for p,r in zip(pixels,reference)]})
            result={"browser":driver.capabilities["browserVersion"],"rows":rows,
                    "source_position_changed_pixels":{
                        "blue_right_to_left":differences(original[1],swapped_reference[0]),
                        "red_left_to_right":differences(original[0],repeated_reference[1])}}
    return result


def verify(result):
    rows={(r["variant"],r["inline"]):r for r in result["rows"]}
    assert len(rows)==len(result["rows"])==14
    for name in ("source","default_prefix","explicit_prefix","normalized_basename"):
        standalone=rows[(name,False)]
        assert standalone["changed_pixels"]==[0,0] and not standalone["id_counts"]
        inline=rows[(name,True)]
        if name in ("default_prefix","normalized_basename"):
            assert max(inline["id_counts"].values())==2
            assert max(inline["changed_pixels"])>0
        else:
            assert sorted(inline["id_counts"].values())==[1,1]
            assert inline["changed_pixels"]==[0,0]
    for name in ("swapped_default","repeated_explicit_identical","repeated_unique_identical"):
        standalone=rows[(name,False)]
        assert standalone["changed_pixels"]==[0,0] and not standalone["id_counts"]
    repeated=rows[("repeated_explicit_identical",True)]
    assert list(repeated["id_counts"].values())==[2] and repeated["changed_pixels"]==[0,0]
    unique=rows[("repeated_unique_identical",True)]
    assert sorted(unique["id_counts"].values())==[1,1] and unique["changed_pixels"]==[0,0]
    swapped=rows[("swapped_default",True)]
    assert list(swapped["id_counts"].values())==[2] and max(swapped["changed_pixels"])>0


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("capture",type=Path);a=p.parse_args()
    r=replay(json.loads(a.capture.read_text(encoding="utf-8")));print(json.dumps(r,sort_keys=True,indent=2),flush=True);verify(r)

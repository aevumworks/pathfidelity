"""Render invented SVG style variants in a real local Chromium browser."""
import argparse
import io
import os
import json
from pathlib import Path

def replay():
    from playwright.sync_api import sync_playwright
    from PIL import Image
    fixtures=json.loads(Path(__file__).with_name("svg-css-captured.json").read_text())
    result=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get("SVG_CHROME_PATH"))
        try:
            page=browser.new_page(viewport={"width":280,"height":160},device_scale_factor=1)
            page.route("**/*",lambda route:route.abort())
            for case in fixtures:
                for width in (280,400):
                    page.set_viewport_size({"width":width,"height":160})
                    for hovered in (False,True):
                        variants={}
                        for kind in ("source","minified","preserved"):
                            page.set_content('<!doctype html><body style="margin:0">'+case[kind]+'</body>')
                            page.mouse.move(120,120)
                            if hovered:page.locator("#swatch").hover(position={"x":40,"y":40})
                            color=page.locator("#swatch").evaluate("(el) => getComputedStyle(el).fill")
                            shot=page.screenshot()
                            pixel=list(Image.open(io.BytesIO(shot)).convert("RGB").getpixel((50,40)))
                            variants[kind]={"fill":color,"pixel":pixel}
                        result.append({"id":case["id"],"width":width,"hovered":hovered,"variants":variants,
                                       "minified_equal":variants["minified"]==variants["source"],
                                       "preserved_equal":variants["preserved"]==variants["source"]})
        finally:browser.close()
    return result
if __name__=="__main__":print(json.dumps(replay(),sort_keys=True,indent=2))

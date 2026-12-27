"""Verify the published static demo in actual Chrome without user interaction."""
from io import BytesIO
import json
from pathlib import Path
import shutil
import tempfile

from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service


def main():
    browser=shutil.which("google-chrome");driver_path=shutil.which("chromedriver")
    if not browser or not driver_path:raise RuntimeError("native Chrome/chromedriver required")
    opts=Options();opts.binary_location=browser
    for arg in ("--headless","--window-size=840,850","--force-device-scale-factor=1","--disable-background-networking"):
        opts.add_argument(arg)
    with tempfile.TemporaryDirectory() as tmp:
        opts.add_argument("--user-data-dir="+tmp+"/profile")
        with webdriver.Chrome(service=Service(driver_path),options=opts) as driver:
            driver.get(Path("inline-ids-demo.html").resolve().as_uri())
            assert driver.execute_async_script("""const done=arguments[arguments.length-1];Promise.all([...document.querySelectorAll('iframe')].flatMap(f=>[...f.contentDocument.images].map(i=>i.decode()))).then(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))),()=>done(false));""")
            rows=driver.execute_script("""return [...document.querySelectorAll('iframe')].map(f=>{const r=f.getBoundingClientRect(),d=f.contentDocument;return {id:f.id,ids:[...d.querySelectorAll('[id]')].map(e=>e.id),centers:[...d.querySelectorAll('.sample')].map(e=>{const s=e.getBoundingClientRect();return [Math.floor(r.x+s.x+s.width/2),Math.floor(r.y+s.y+s.height/2)]})}})""")
            assert [r["id"] for r in rows]==["isolated","collision","fixed"]
            assert driver.execute_script("return devicePixelRatio")==1
            with Image.open(BytesIO(driver.get_screenshot_as_png())) as im:
                rgb=im.convert("RGB")
                for r in rows:
                    r["samples"]=[list(rgb.getpixel(tuple(p))) for p in r["centers"]]
                    r["dominant"]=["red" if c[0]>c[2]+40 else "blue" if c[2]>c[0]+40 else "ambiguous" for c in r["samples"]]
            assert [r["dominant"] for r in rows]==[["red","blue"],["red","red"],["red","blue"]]
            assert not rows[0]["ids"] and rows[1]["ids"]==["badge_svg__a"]*2
            assert rows[2]["ids"]==["light-badge__a","dark-badge__a"]
            print(json.dumps({"browser":driver.capabilities["browserVersion"],"rows":rows},sort_keys=True,indent=2))


if __name__=="__main__":main()

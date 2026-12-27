"""Native Pillow resave and optional ImageMagick output, actual Chrome rendering."""
import argparse,base64,json,shutil,struct,subprocess,tempfile
from io import BytesIO
from pathlib import Path
from png_gamma_replay import fixture,svg,JS
from png_sample_receipt import compare

def replay(browser,driver=None,playwright=False,magick=None):
    import PIL
    from PIL import Image,PngImagePlugin
    approved=fixture(100000)
    outs={"approved":approved}
    with Image.open(BytesIO(approved)) as image:
        normal=BytesIO();image.save(normal,format="PNG");outs["pillow_default"]=normal.getvalue()
        meta=PngImagePlugin.PngInfo();meta.add(b"gAMA",struct.pack(">I",100000))
        preserved=BytesIO();image.save(preserved,format="PNG",pnginfo=meta,compress_level=0)
        outs["pillow_preserved_recompressed"]=preserved.getvalue()
    if magick:
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/"source.png";source.write_bytes(approved)
            for key,args in (("magick_copy",[]),("magick_strip",["-strip"])):
                dest=root/(key+".png")
                subprocess.run([magick,str(source),*args,"PNG24:"+str(dest)],capture_output=True,check=True,timeout=30)
                outs[key]=dest.read_bytes()
    uris={name:"data:image/svg+xml;base64,"+base64.b64encode(svg(data)).decode() for name,data in outs.items()}
    if playwright:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            with p.chromium.launch(executable_path=browser,headless=True,chromium_sandbox=True,args=["--disable-background-networking","--no-first-run"]) as b:
                version=b.version;page=b.new_page();rgba={name:page.evaluate(JS,uri) for name,uri in uris.items()}
    else:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        opts=webdriver.ChromeOptions();opts.binary_location=browser
        for arg in ("--headless","--disable-background-networking","--no-first-run"):opts.add_argument(arg)
        with webdriver.Chrome(service=Service(driver),options=opts) as b:
            b.get("about:blank");b.set_script_timeout(20);version=b.capabilities.get("browserVersion")
            rgba={n:b.execute_async_script("const done=arguments[arguments.length-1];("+JS+")(arguments[0]).then(done,e=>done({error:String(e)}));",u) for n,u in uris.items()}
    result={"chrome":version,"pillow":PIL.__version__,"cases":{}}
    if magick:result["imagemagick"]=subprocess.check_output([magick,"-version"],text=True).splitlines()[0]
    for name,data in outs.items():
        pixel=rgba[name]
        if not isinstance(pixel,list) or len(pixel)!=16:raise ValueError("native render missing")
        receipt=compare(approved,data)
        result["cases"][name]={"receipt":receipt,"rgba":pixel,
                               "render_matches":pixel==rgba["approved"]}
    a=result["cases"]
    assert all(r["receipt"]["decoded_rgb_matches"] for r in a.values())
    assert not a["pillow_default"]["receipt"]["colour_declarations_match"] and not a["pillow_default"]["render_matches"]
    assert a["pillow_preserved_recompressed"]["receipt"]["matches"] and a["pillow_preserved_recompressed"]["render_matches"]
    assert not a["pillow_preserved_recompressed"]["receipt"]["compressed_idat_matches"]
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--browser",default="google-chrome");p.add_argument("--driver",default="chromedriver");p.add_argument("--playwright",action="store_true");p.add_argument("--magick");a=p.parse_args()
    b=shutil.which(a.browser);d=None if a.playwright else shutil.which(a.driver);m=shutil.which(a.magick) if a.magick else None
    if not b or (not a.playwright and not d) or (a.magick and not m):p.exit(2,"installed requested native tool required\n")
    print(json.dumps(replay(b,d,a.playwright,m),indent=2,sort_keys=True))
if __name__=="__main__":main()

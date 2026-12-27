"""Native PNG colour declaration experiment, embedded in a static SVG."""
import argparse,base64,binascii,json,os,shutil,struct,subprocess,tempfile,zlib
from pathlib import Path
from png_colour_receipt import compare

SAMPLES=bytes([100,120,150,150,100,50,32,32,32,192,192,192])
def chunk(kind,data):
    return struct.pack(">I",len(data))+kind+data+struct.pack(">I",binascii.crc32(kind+data)&0xffffffff)
def fixture(gamma):
    raw=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",4,1,8,2,0,0,0))
    if gamma is not None:raw+=chunk(b"gAMA",struct.pack(">I",gamma))
    return raw+chunk(b"IDAT",zlib.compress(b"\0"+SAMPLES))+chunk(b"IEND",b"")
def svg(png):
    encoded=base64.b64encode(png).decode()
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="4" height="1"><image xlink:href="data:image/png;base64,{encoded}" width="4" height="1"/></svg>'.encode()
JS="""async (uri)=>{const i=new Image();i.src=uri;await i.decode();const c=document.createElement('canvas');c.width=4;c.height=1;const x=c.getContext('2d',{colorSpace:'srgb'});x.drawImage(i,0,0);return Array.from(x.getImageData(0,0,4,1).data)}"""
def replay(browser,driver=None,playwright=False,inkscape=False):
    from PIL import Image
    from io import BytesIO
    pngs={n:fixture(g) for n,g in (("untagged",None),("gamma45",45455),("linear",100000))}
    uris={n:"data:image/svg+xml;base64,"+base64.b64encode(svg(v)).decode() for n,v in pngs.items()}
    raw={n:list(Image.open(BytesIO(v)).convert("RGB").tobytes()) for n,v in pngs.items()}
    assert all(bytes(v)==SAMPLES for v in raw.values())
    if playwright:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            with p.chromium.launch(executable_path=browser,headless=True,chromium_sandbox=True,args=["--disable-background-networking","--no-first-run"]) as b:
                page=b.new_page();version=b.version
                rendered={n:page.evaluate(JS,u) for n,u in uris.items()}
    else:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        options=webdriver.ChromeOptions();options.binary_location=browser
        for arg in ("--headless","--disable-background-networking","--no-first-run"):options.add_argument(arg)
        with webdriver.Chrome(service=Service(driver),options=options) as b:
            b.set_script_timeout(20);b.get("about:blank");version=b.capabilities.get("browserVersion")
            rendered={n:b.execute_async_script("const done=arguments[arguments.length-1]; ("+JS+")(arguments[0]).then(done, e=>done({error:String(e)}));",u) for n,u in uris.items()}
    assert all(isinstance(v,list) and len(v)==16 for v in rendered.values())
    receipts={n:compare(pngs["untagged"],v) for n,v in pngs.items()}
    assert all(r["compressed_idat_matches"] for r in receipts.values())
    assert not receipts["linear"]["colour_declarations_match"]
    assert rendered["linear"]!=rendered["untagged"]
    result={"chrome":version,"raw_rgb":raw,"browser_rgba":rendered,"receipts":receipts,
            "linear_browser_changed_pixels":sum(rendered["linear"][i:i+4]!=rendered["untagged"][i:i+4] for i in range(0,16,4))}
    if inkscape:
        output={}
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            env={**os.environ,"XDG_CONFIG_HOME":str(root/"config"),"XDG_CACHE_HOME":str(root/"cache"),"INKSCAPE_PROFILE_DIR":str(root/"profile")}
            for n,v in pngs.items():
                source=root/(n+".svg");target=root/(n+".png");source.write_bytes(svg(v))
                subprocess.run(["inkscape",str(source),"--export-filename="+str(target)],check=True,capture_output=True,timeout=30,env=env)
                output[n]=list(Image.open(target).convert("RGBA").tobytes())
        result["inkscape"]=subprocess.check_output(["inkscape","--version"],text=True).strip()
        result["inkscape_rgba"]=output
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--browser",default="google-chrome");p.add_argument("--driver",default="chromedriver");p.add_argument("--playwright",action="store_true");p.add_argument("--inkscape",action="store_true");a=p.parse_args()
    b=shutil.which(a.browser);d=None if a.playwright else shutil.which(a.driver)
    if not b or (not a.playwright and not d):p.exit(2,"installed native browser required\n")
    print(json.dumps(replay(b,d,a.playwright,a.inkscape),indent=2,sort_keys=True))
if __name__=="__main__":main()

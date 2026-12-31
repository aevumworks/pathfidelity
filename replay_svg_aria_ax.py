"""Observe Chrome AX role/name/description on the root of a local inline SVG."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

VARIANTS=("fixture","default","preserve","no-cleanup","preserve-both")
APPROVED={"ignored":False,"role":"image","name":"Delivery Receipt","description":"Two checks"}

def extract(nodes, backend_id):
    matches=[n for n in nodes if n.get("backendDOMNodeId")==backend_id]
    if len(matches)!=1:raise ValueError("root AX observation unavailable")
    n=matches[0]
    if type(n.get("ignored")) is not bool:raise ValueError("missing AX ignored status")
    return {"ignored":n["ignored"],**{k:n.get(k,{}).get("value") for k in ("role","name","description")}}

def compare(rows):
    if set(rows)!=set(VARIANTS):raise ValueError("incomplete AX roster")
    if rows["fixture"]!=APPROVED:raise ValueError("source AX control differs from approved role/name/description")
    return {key:{"observed":row,"match":row==APPROVED} for key,row in rows.items()}

def replay(svgo):
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    browser=shutil.which("google-chrome");driver=shutil.which("chromedriver")
    if not browser or not driver:raise RuntimeError("native Chrome and ChromeDriver required")
    with tempfile.TemporaryDirectory() as td:
        work=Path(td)
        subprocess.run(["node",str(Path(__file__).with_name("capture_svg_aria.cjs")),str(svgo),td],check=True,timeout=30)
        options=Options();options.binary_location=browser
        for arg in ("--headless","--disable-background-networking","--window-size=400,250","--user-data-dir="+td+"/profile"):
            options.add_argument(arg)
        rows={}
        with webdriver.Chrome(service=Service(driver),options=options) as b:
            for name in VARIANTS:
                html=work/(name+".html")
                html.write_text('<!doctype html><meta charset="utf-8"><title>Local fixture</title>'+ (work/(name+".svg")).read_text(encoding="utf-8"),encoding="utf-8")
                b.get(html.as_uri())
                document=b.execute_cdp_cmd("DOM.getDocument",{"depth":1})
                root=b.execute_cdp_cmd("DOM.querySelector",{"nodeId":document["root"]["nodeId"],"selector":"svg"})["nodeId"]
                if not root:raise ValueError("SVG DOM root absent")
                backend=b.execute_cdp_cmd("DOM.describeNode",{"nodeId":root})["node"]["backendNodeId"]
                ax=b.execute_cdp_cmd("Accessibility.getPartialAXTree",{"backendNodeId":backend,"fetchRelatives":False})
                rows[name]=extract(ax["nodes"],backend)
            return {"browser":b.capabilities["browserVersion"],"rows":compare(rows)}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("svgo",type=Path);a=p.parse_args()
    print(json.dumps(replay(a.svgo),sort_keys=True))
if __name__=="__main__":main()

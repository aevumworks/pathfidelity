"""Run the identical rotation-origin SVG fixtures through a native Chrome raster."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from replay_pathlength_browser import Extract
from rotation_origin_replay import fixture

SCRIPT=r"""
const fixtures=__FIXTURES__;
(async()=>{
try {
  const images={};
  for (const [name,svg] of Object.entries(fixtures)) {
    const img=new Image();
    img.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg);
    await img.decode();
    if(img.naturalWidth!==100||img.naturalHeight!==100)throw Error("unexpected dimensions");
    const canvas=document.createElement("canvas");canvas.width=100;canvas.height=100;
    const ctx=canvas.getContext("2d");ctx.drawImage(img,0,0);
    images[name]=ctx.getImageData(0,0,100,100).data;
  }
  const rows=[];
  for(const [name,data] of Object.entries(images)){
    let minX=100,minY=100,maxX=-1,maxY=-1,different=0;
    const ref=images[name.replace("_css","_attribute")];
    for(let i=0;i<data.length;i+=4){
      const index=i/4,x=index%100,y=Math.floor(index/100);
      if(data[i+3]>0){minX=Math.min(x,minX);minY=Math.min(y,minY);maxX=Math.max(x,maxX);maxY=Math.max(y,maxY);}
      if([0,1,2,3].some(c=>data[i+c]!==ref[i+c]))different++;
    }
    rows.push({variant:name,alpha_bounds:maxX<0?null:[minX,minY,maxX+1,maxY+1],
      different_from_attribute_pixels:different});
  }
  document.getElementById("result").textContent=JSON.stringify({rows});
}catch(error){document.getElementById("result").textContent=JSON.stringify({error:String(error)});}
})();
"""


def verify(report):
    rows={row["variant"]:row for row in report["rows"]}
    expected={"unrotated":[20,20,60,40],"origin_zero":None,
              "fill_box_css":[30,10,50,50],"fill_box_attribute":[30,10,50,50],
              "view_box_css":[60,20,80,60],"view_box_attribute":[60,20,80,60]}
    if len(report["rows"])!=len(expected) or set(rows)!=set(expected):
        raise ValueError("unexpected fixtures")
    for name,bounds in expected.items():
        if rows[name]["alpha_bounds"]!=bounds or rows[name]["different_from_attribute_pixels"]!=0:
            raise ValueError("unexpected browser control")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--browser",default="google-chrome")
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);html=root/"fixture.html"
        html.write_text('<!doctype html><pre id="result">pending</pre><script>'+
                        SCRIPT.replace("__FIXTURES__",json.dumps(fixture()))+'</script>',encoding="utf-8")
        proc=subprocess.run([a.browser,"--headless","--dump-dom","--no-first-run",
                             "--disable-background-networking","--virtual-time-budget=3000",
                             "--user-data-dir="+str(root/"profile"),html.as_uri()],
                            capture_output=True,text=True,check=True,timeout=60)
        parsed=Extract();parsed.feed(proc.stdout)
        report=json.loads("".join(parsed.parts));print(json.dumps(report,indent=2),flush=True)
        verify(report)


if __name__=="__main__":main()

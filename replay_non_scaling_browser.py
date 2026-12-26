"""Run identical non-scaling SVG fixtures in a real installed Chrome image renderer."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from non_scaling_stroke_replay import fixture
from replay_pathlength_browser import Extract

SCRIPT=r"""
const fixtures = __FIXTURES__;
async function raster(svg, scale) {
  const img=new Image();
  img.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg);
  await img.decode();
  const width=180*scale,height=150*scale;
  if(img.naturalWidth!==width||img.naturalHeight!==height)throw Error("unexpected viewport");
  const canvas=document.createElement("canvas");
  canvas.width=width;canvas.height=height;
  const ctx=canvas.getContext("2d");
  ctx.drawImage(img,0,0);
  return {width,height,data:ctx.getImageData(0,0,width,height).data};
}
(async()=>{
 try {
  const result=[];
  for(const scale of [1,2]){
   const images={};
   for(const [name,svg] of Object.entries(fixtures[scale]))images[name]=await raster(svg,scale);
   const ref=images.source.data;
   for(const [name,img] of Object.entries(images)){
    let different=0,vertical=0,horizontal=0;
    for(let i=0;i<ref.length;i+=4)
     if([0,1,2,3].some(c=>img.data[i+c]!==ref[i+c]))different++;
    const alpha=(x,y)=>img.data[(y*img.width+x)*4+3];
    for(let x=25*scale;x<55*scale;x++)if(alpha(x,40*scale)>=128)vertical++;
    for(let y=10*scale;y<35*scale;y++)if(alpha(80*scale,y)>=128)horizontal++;
    result.push({viewport_scale:scale,variant:name,vertical_width_px:vertical,
                 horizontal_width_px:horizontal,different_rgba_pixels:different});
   }
  }
  document.getElementById("result").textContent=JSON.stringify({rows:result});
 } catch(err) {
  document.getElementById("result").textContent=JSON.stringify({error:String(err)});
 }
})();
"""


def script():
    return SCRIPT.replace("__FIXTURES__",json.dumps({s:fixture(s) for s in (1,2)}))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--browser",default="google-chrome")
    p.add_argument("--dump-script",action="store_true",help="emit JavaScript fixture for inspection, not a browser observation")
    args=p.parse_args()
    if args.dump_script:
        print(script());return
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);html=root/"fixture.html"
        html.write_text('<!doctype html><meta charset="utf-8"><pre id="result">pending</pre><script>'+
                        script()+'</script>',encoding="utf-8")
        proc=subprocess.run([args.browser,"--headless","--dump-dom","--no-first-run",
                             "--disable-background-networking","--virtual-time-budget=3000",
                             "--user-data-dir="+str(root/"profile"),html.as_uri()],
                            capture_output=True,text=True,check=True,timeout=60)
        parsed=Extract();parsed.feed(proc.stdout)
        report=json.loads("".join(parsed.parts))
        print(json.dumps(report,indent=2),flush=True)
        if "error" in report:raise ValueError("browser fixture failed")
        rows={(r["viewport_scale"],r["variant"]):r for r in report["rows"]}
        assert len(rows)==8
        for scale in (1,2):
            for name in ("source","preserved"):
                row=rows[scale,name]
                assert (row["vertical_width_px"],row["horizontal_width_px"],row["different_rgba_pixels"])==(4,4,0)
        assert rows[1,"dropped"]["different_rgba_pixels"]==0
        assert rows[2,"dropped"]["different_rgba_pixels"]>0
        assert (rows[2,"dropped"]["vertical_width_px"],rows[2,"dropped"]["horizontal_width_px"])==(8,8)


if __name__=="__main__":main()

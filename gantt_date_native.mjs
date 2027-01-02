import {createRequire} from "node:module";
import {pathToFileURL} from "node:url";
import {resolve} from "node:path";
import {spawnSync} from "node:child_process";
import {createHash} from "node:crypto";
import {mkdtempSync,writeFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";

const req=createRequire(resolve(process.argv[2],"package.json"));
const {default:m}=await import(pathToFileURL(req.resolve("mermaid")).href);
const version=req("mermaid/package.json").version;
m.initialize({startOnLoad:false,deterministicIds:true});
const fixture=[["2023-02-27","2023-02-28",true],["2023-02-27","2023-02-29",false],["2023-02-27","2023-02-30",false],["2024-02-27","2024-02-29",true],["2024-04-27","2024-04-30",true],["2024-04-27","2024-04-31",false]];
const root=mkdtempSync(join(tmpdir(),"gantt-date-"));
const records=[];
try {
  for (const [anchor,target,valid] of fixture) {
    const source=`gantt\ndateFormat YYYY-MM-DD\ntodayMarker off\nsection Work\nAnchor :a, ${anchor}, 2d\nTarget :b, ${target}, 3d\n`;
    const path=join(root,"fixture.mmd");writeFileSync(path,source);
    const hash=createHash("sha256").update(source).digest("hex");
    const gate=spawnSync(process.env.PYTHON||"python",["-S","-B","gantt_date_preflight.py",path,"--source-sha256",hash],{encoding:"utf8"});
    if (gate.status!==(valid?0:1)) throw Error(gate.stdout+gate.stderr);
    const prepared=await m.prepare(source);
    const result=await m.render("capture",source);
    const rect=id=>{
      const tag=result.svg.match(new RegExp(`<rect[^>]+data-id="${id}"[^>]*>`))?.[0];
      if (!tag) throw Error("missing task rectangle");
      return ["x","width"].map(k=>Number(tag.match(new RegExp(`\\b${k}="([^"]+)"`))[1]));
    };
    const [start,width]=rect("a"),[other]=rect("b");
    records.push({anchor,target,valid,gate:gate.status,prepareWarnings:prepared.warnings.length,renderWarnings:result.warnings.length,relativeDays:Number(((other-start)/width*2).toFixed(3))});
  }
} finally {rmSync(root,{recursive:true,force:true});}
console.log(JSON.stringify({version,tz:process.env.TZ,records},null,2));

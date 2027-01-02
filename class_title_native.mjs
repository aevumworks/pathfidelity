import {createRequire} from "node:module";
import {pathToFileURL} from "node:url";
import {resolve,join} from "node:path";
import {spawnSync} from "node:child_process";
import {createHash} from "node:crypto";
import {mkdtempSync,writeFileSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
const req=createRequire(resolve(process.argv[2],"package.json"));
const {default:m}=await import(pathToFileURL(req.resolve("mermaid")).href);
m.initialize({startOnLoad:false,deterministicIds:true});
const version=req("mermaid/package.json").version;
const refs={
  relation:"Repository <|-- UserRepository",
  member:"Repository : +x",
  bare:"class Repository",
  namespace:"namespace storage {\nclass Repository\n}"
};
const root=mkdtempSync(join(tmpdir(),"class-title-"));
const rows=[];
const hash=s=>createHash("sha256").update(s).digest("hex");
try{
 for(const generic of ["T","Item","Value"]){
  for(const [kind,reference] of Object.entries(refs)){
   for(const referenceFirst of [true,false]){
    const decl=`class Repository~${generic}~ {\n+find(id) ${generic}\n}`;
    const source="classDiagram\n"+(referenceFirst?[reference,decl]:[decl,reference]).join("\n");
    const prepared=await m.prepare(source);
    const result=await m.render("capture",source);
    const plan={Repository:`Repository<${generic}>`};
    if(kind==="relation")plan.UserRepository="UserRepository";
    const planBytes=JSON.stringify(plan);
    const planPath=join(root,"plan.json"),svgPath=join(root,"output.svg");
    writeFileSync(planPath,planBytes);writeFileSync(svgPath,result.svg);
    const check=spawnSync(process.env.PYTHON||"python",["-S","-B","class_title_receipt.py",svgPath,planPath,"--plan-sha256",hash(planBytes)],{encoding:"utf8"});
    if(![0,1].includes(check.status))throw Error(check.stdout+check.stderr);
    const report=JSON.parse(check.stdout);
    if(report.matched===referenceFirst)throw Error("unexpected title outcome");
    if(readFileSync(planPath,"utf8")!==planBytes||readFileSync(svgPath,"utf8")!==result.svg)throw Error("input changed");
    const parsed=prepared.parse.model.classes.find(x=>x.id==="Repository").type;
    rows.push({generic,kind,referenceFirst,parsed,prepareWarnings:prepared.warnings.length,renderWarnings:result.warnings.length,receipt:report});
   }
  }
 }
 // Also rerender the two portable demo sources and compare title receipts
 // rather than requiring exact font-dependent SVG geometry.
 for(const [name,expected] of [["wrong",1],["correct",0]]){
  const demo=resolve("class-title-demo",name+".mmd");
  const actual=await m.render("capture",readFileSync(demo,"utf8"));
  const output=join(root,"demo.svg");writeFileSync(output,actual.svg);
  const planPath=resolve("class-title-demo","approved.json");
  const result=spawnSync(process.env.PYTHON||"python",["-S","-B","class_title_receipt.py",output,planPath,"--plan-sha256",hash(readFileSync(planPath))],{encoding:"utf8"});
  if(result.status!==expected)throw Error("demo render disagrees");
 }
}finally{rmSync(root,{recursive:true,force:true})}
console.log(JSON.stringify({version,cases:rows.length,wrong:rows.filter(x=>!x.receipt.matched).length,rows},null,2));

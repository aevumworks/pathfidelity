import fs from 'node:fs';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const imported=await import(pathToFileURL(path.resolve(process.argv[2])).href);
const opentype=imported.default??imported;
const approved=JSON.parse(fs.readFileSync('approved.json','utf8'));
const convert=c=>{switch(c.type){case'M':return ["moveTo",[[c.x,c.y]]];case'L':return ["lineTo",[[c.x,c.y]]];case'C':return ["curveTo",[[c.x1,c.y1],[c.x2,c.y2],[c.x,c.y]]];case'Z':return ["closePath",[]];default:throw Error("unrecognized command")}};
const rows=[];
for(const f of approved.fonts){
 const bytes=fs.readFileSync('fonts/'+f.path);
 if(crypto.createHash('sha256').update(bytes).digest('hex')!==f.sha256)throw Error("fixture bytes");
 let font;
 try{font=opentype.parse(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))}
 catch(e){rows.push({path:f.path,format:f.format,sha256:f.sha256,parsed:false,error:String(e.message)});continue}
 const glyphs=[];
 for(const g of f.glyphs){
  try{
    const outline=font.glyphs.get(g.id).path.commands.map(convert);
    glyphs.push({id:g.id,outline});
  }catch(e){glyphs.push({id:g.id,error:String(e.message)})}
 }
 rows.push({path:f.path,format:f.format,sha256:f.sha256,upem:font.unitsPerEm,parsed:true,glyphs});
}
console.log(JSON.stringify({fonts:rows},null,2));

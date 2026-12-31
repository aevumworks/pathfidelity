const fs=require('node:fs');
const path=require('node:path');
const {optimize,VERSION}=require(process.argv[2]);
const dst=process.argv[3];
if(VERSION!=='4.1.0'||!dst)throw Error('pinned SVGO 4.1.0 and output directory required');
const source=fs.readFileSync(path.join(__dirname,'svg-aria-source.svg'),'utf8');
const preserve={preserve:['title','suffix','detail']};
const preset=overrides=>({plugins:[{name:'preset-default',params:{overrides}}]});
fs.writeFileSync(path.join(dst,'fixture.svg'),source);
for(const [name,config] of [['default',{}],['preserve',preset({cleanupIds:preserve})],
 ['no-cleanup',preset({cleanupIds:false})],['preserve-both',preset({cleanupIds:preserve,removeUnknownsAndDefaults:{keepRoleAttr:true}})]]){
  fs.writeFileSync(path.join(dst,name+'.svg'),optimize(source,config).data);
}

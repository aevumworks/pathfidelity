import {createRequire} from 'node:module';
import {resolve} from 'node:path';
const req=createRequire(resolve(process.argv[2],'package.json'));
const {optimize}=req('svgo');
const fixtures=[
 ['nested','.a{fill:rgb(35,90,160);&:hover{fill:rgb(240,90,45)}}'],
 ['range','.a{fill:rgb(35,90,160)} @media (width >= 300px){.a{fill:rgb(240,90,45)}}'],
 ['traditional','.a{fill:rgb(35,90,160)} @media (min-width:300px){.a{fill:rgb(240,90,45)}}'],
 ['ordinary','.a{fill:rgb(35,90,160)} .a:hover{fill:rgb(240,90,45)}']
];
console.log(JSON.stringify(fixtures.map(([id,css])=>{
 const source='<svg xmlns="http://www.w3.org/2000/svg" width="100" height="80" viewBox="0 0 100 80"><style><![CDATA['+css+']]></style><rect id="swatch" class="a" width="100" height="80"/></svg>';
 return {id,source,minified:optimize(source,{plugins:['minifyStyles']}).data,preserved:optimize(source,{plugins:[]}).data};
}),null,2));

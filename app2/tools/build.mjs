import fs from 'fs'; import {minify} from 'terser'; import * as csso from 'csso';
const [src,dst]=process.argv.slice(2);
let s=fs.readFileSync(src,'utf8'); let out='', last=0, m;
const re=/<(script|style)>([\s\S]*?)<\/\1>/g;
while((m=re.exec(s))){ out+=s.slice(last,m.index); let body=m[2];
  if(m[1]==='script'){ const r=await minify(body,{compress:{passes:1},mangle:{toplevel:false},format:{comments:false}}); body=r.code; }
  else body=csso.minify(body,{restructure:false}).css;
  out+=`<${m[1]}>${body}</${m[1]}>`; last=re.lastIndex; }
out+=s.slice(last);
// collapse markup whitespace and comments outside script/style
const parts=out.split(/(<(?:script|style|pre|textarea)\b[\s\S]*?<\/(?:script|style|pre|textarea)>)/);
for(let i=0;i<parts.length;i+=2) parts[i]=parts[i].replace(/<!--[\s\S]*?-->/g,'').replace(/>\s+</g,'><').replace(/\s{2,}/g,' ');
fs.writeFileSync(dst,parts.join(''));
console.log(dst, Buffer.byteLength(s), '->', fs.statSync(dst).size);

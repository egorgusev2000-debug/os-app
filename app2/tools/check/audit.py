import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools'); import t
from playwright.async_api import async_playwright
JS='''()=>{const S3=OS3D,len=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]),mix=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
const loc=(F,o,p)=>{const d=[p[0]-o[0],p[1]-o[1],p[2]-o[2]];return [F[0]*d[0]+F[3]*d[1]+F[6]*d[2],F[1]*d[0]+F[4]*d[1]+F[7]*d[2],F[2]*d[0]+F[5]*d[1]+F[8]*d[2]]};
const segd=(p,a,b)=>{const ab=b.map((v,i)=>v-a[i]),ap=p.map((v,i)=>v-a[i]);const l=ab.reduce((s,v)=>s+v*v,0);const k=Math.max(0,Math.min(1,ab.reduce((s,v,i)=>s+v*ap[i],0)/l));return [len(p,mix(a,b,k)),k]};
const out=[];for(const id of Object.keys(MOVES)){const d=MOVES[id],pr=S3.prep(d);const w={};for(let f=0;f<16;f++){const s=S3.solve(S3.sample(pr,pr.total*f/16).p);
 for(const q of ['L','R']){const E=s['E'+q],W=s['W'+q],T=s['T'+q];
  const P=[[mix(E,W,.5),3.6,'fa'],[mix(E,W,.8),3,'fa'],[W,2.6,'hand'],[mix(W,T,.4),1.8,'hand'],[mix(W,T,.8),1.2,'hand'],[E,3.8,'el']];
  for(const [p,r,n] of P){const h=loc(s.Fh,s.HC,p);const e=Math.sqrt((h[0]/(7.6+r))**2+(h[1]/(11.5+r))**2+(h[2]/(9.8+r))**2);const pen=(1-e)*10;if(pen>1.2){const k=n+q+'>голова';w[k]=Math.max(w[k]||0,pen)}
   const x=loc(s.Ft,s.L1,p);if(x[1]>2&&x[1]<24){const a=15.5,b=10.5,e2=Math.sqrt((x[0]/(a+r*.6))**2+((x[2]+0)/(b+r*.6))**2);const p2=(1-e2)*12;if(p2>1.8){const k=n+q+'>грудь';w[k]=Math.max(w[k]||0,p2)}}
   for(const g of ['L','R']){const [ds]=segd(p,mix(s['H'+g],s['K'+g],.15),s['K'+g]);const p3=6.6+r-ds;if(p3>2.2){const k=n+q+'>бедро'+g;w[k]=Math.max(w[k]||0,p3)}}}
  const o=q=='L'?'R':'L';const [d2]=segd(W,s['E'+o],s['W'+o]);if(d2<2.5)w['кисти'+q]=2.5-d2;
  const [d3]=segd(s['K'+q],s['K'+o],s['A'+o]);if(d3<7)w['колено'+q+'>голень']=7-d3;
  for(const [n,A,B2,F] of [['локоть','S','W','Fu'],]){}
 }} if(Object.keys(w).length)out.push(id+(d.mc?'*':'')+': '+Object.entries(w).map(([k,v])=>k+' '+v.toFixed(1)).join(', '))}
 return out.join('\\n')}'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await t.page(b); print(await pg.evaluate(JS)); await b.close()
asyncio.run(main())

"""предметы не должны входить в тело: глубина пересечения шара гири и гантелей с костями-капсулами, см"""
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools'); import t,hero_route
from playwright.async_api import async_playwright
JS="""()=>{const out=[];const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],len=a=>Math.hypot(...a);
const pd=(p,a,b)=>{const d=sub(b,a),t=Math.max(0,Math.min(1,dot(sub(p,a),d)/(dot(d,d)||1)));return len([p[0]-a[0]-d[0]*t,p[1]-a[1]-d[1]*t,p[2]-a[2]-d[2]*t])};
for(const id in MOVES){const d=MOVES[id];if(!(d.props||[]).some(q=>/^kb|db/.test(q.t)))continue;const pr=OS3D.prep(d);const w={};
 for(let i=0;i<32;i++){const sk=OS3D.frameModel(pr,pr.total*i/32,d).model.sk;const P=OS3D.propParts(d,sk);
  for(const p of P){let c,r;if(p.k==='sph'){c=p.c;r=p.r}else if(p.flat){c=[0,1,2].map(k=>(p.a[k]+p.b[k])/2);r=p.ra}else continue;
   const S=[['бедро','HL','KL',7.2],['бедро','HR','KR',7.2],['голень','KL','AL',4.6],['голень','KR','AR',4.6],['корпус','P0','C7',10.5],['предплечье','EL','WL',3.4],['предплечье','ER','WR',3.4],['плечо','SL','EL',4.6],['плечо','SR','ER',4.6],['голова','HC','HC',9.5]];
   for(const [n,a,b,q] of S){const e=r+q-pd(c,sk[a],sk[b]);if(e>.6&&e>(w[n]||0))w[n]=+e.toFixed(1)}
   const fl=r-c[1];if(fl>.4&&fl>(w['пол']||0))w['пол']=+fl.toFixed(1)}}
 out.push([id,w])}return out}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':375,'height':812}); pg=await c.new_page(); await pg.route('**/*',hero_route.route); await pg.goto('http://127.0.0.2:8797/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.querySelector('#overlay [data-act=o2go]')?.click()"); await pg.wait_for_timeout(4000); [print(i,w) for i,w in await pg.evaluate(JS)]; await b.close()
asyncio.run(main())

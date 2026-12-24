# упоры: сгиб локтя, высота кисти, прямизна колена в ключевых кадрах
import asyncio,sys; sys.path.insert(0,'/home/claude/tools'); import t
from playwright.async_api import async_playwright
JS='''(only)=>{const R=[];const s=(a,b)=>a.map((v,i)=>v-b[i]),d=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],l=a=>Math.hypot(...a);
for(const id in MOVES){if(only.length&&!only.includes(id))continue;const def=MOVES[id];if(!def.kf)continue;let pr;try{pr=OS3D.prep(def)}catch(e){continue}let T=0;const out=[];def.kf.forEach((k,i)=>{T+=(k.d||0);const sk=OS3D.frameModel(pr,Math.min(T+(k.h||0)*.5,pr.total-1),def).model.sk;const row=[];for(const q of 'LR'){const W=sk['W'+q],E=sk['E'+q],S=sk['S'+q];if(W[1]>14)continue;const f=180-Math.acos(d(s(S,E),s(W,E))/l(s(S,E))/l(s(W,E)))*57.3;row.push(q+Math.round(f)+'@S'+Math.round(S[1])+'/z'+Math.round(W[2]-S[2])+'/x'+Math.round(Math.abs(W[0])-Math.abs(S[0])))}if(row.length)out.push(i+':'+row.join(' '))});if(out.length)R.push(id+'  '+out.join(' | '))}return R}'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await t.page(b); await pg.wait_for_timeout(500); print('\n'.join(await pg.evaluate(JS,sys.argv[1:]))); await b.close()
asyncio.run(main())

import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools'); import t
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); pg=await t.page(b)
        r=await pg.evaluate("()=>{const inp=OS3R.input(1.2),d=OS3B(inp);return {sk:inp.sk,bones:inp.bones,def:OS3R.DEF.map(x=>[x[0],x[1],x[2]]),P:Array.from(d.P),CL:Array.from(d.CL),LM:Array.from(d.LM),RL:Array.from(d.RL),nv:d.nv,sex:OS3D.BODY.sex}}")
        json.dump(r,open('/home/claude/body/rest.json','w')); print(r['sex'],r['nv']); await b.close()
asyncio.run(main())

import asyncio,sys
sys.path.insert(0,'/home/claude/tools'); import t
F='/home/claude/tools/node_modules/@fontsource/'; orig=t.route
async def route(r):
    u=r.request.url
    if ':8796/' in u: await r.fulfill(path=F+u.split(':8796/')[1],headers={'access-control-allow-origin':'*','content-type':'font/woff2'})
    else: await orig(r)
t.route=route
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,timezone_id='America/Los_Angeles'); pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:300])); pg.on('console',lambda m:er.append(m.text[:300]) if m.type in('warning','error') and 'OS3G' in m.text else None)
        await pg.route('**/*',t.route); await pg.goto('http://127.0.0.2:8797/index.html'); await pg.wait_for_timeout(7000); await pg.screenshot(path=t.OUT+'x0.png')
        await pg.evaluate("document.querySelector('#overlay [data-act=o2go]')?.click()"); await pg.wait_for_timeout(800)
        import time; ims=[]
        for k in sys.argv[1:]:
            await pg.evaluate("k=>{const q=document.createElement('button');q.dataset.act='ex';q.dataset.v=k;(document.querySelector('main,#app,.app')||document.body).appendChild(q);q.click();q.remove()}",k); await pg.wait_for_timeout(9000); await pg.screenshot(path=t.OUT+'e_'+k+'.png'); ims.append(t.OUT+'e_'+k+'.png')
            await pg.evaluate("document.querySelector('[data-act=sheet-x],[data-act=sheet-close],.sheet .iconbtn')?.click()"); await pg.wait_for_timeout(600)
        print(er); m=Image.new('RGB',(780*len(ims),1688)); [m.paste(Image.open(f),(780*j,0)) for j,f in enumerate(ims)]; m.resize((390*len(ims),844)).save(t.OUT+'E.png'); await b.close()
asyncio.run(main())

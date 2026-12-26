"""снимки главных экранов: python3 des.py OUT [light] [w]"""
import asyncio,sys
sys.path.insert(0,'/home/claude/tools'); import t,hero_route
from playwright.async_api import async_playwright
from PIL import Image
OUT=sys.argv[1]; th='light' if 'light' in sys.argv else 'dark'; W=int(next((a for a in sys.argv[2:] if a.isdigit()),390)); SC=2
STEPS=[('today',None),('today',700),('today',1400),('lib',None),('lib',760),('path',None),('path',800),('progress',None),('progress',800)]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport={'width':W,'height':844},device_scale_factor=SC,color_scheme=th); pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:200]))
        await pg.route('**/*',hero_route.route); await pg.goto('http://127.0.0.2:8797/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.querySelector('#overlay [data-act=o2go]')?.click()"); await pg.wait_for_timeout(800)
        tabs=await pg.evaluate("[...document.querySelectorAll('.tab')].map(x=>x.dataset.v+':'+x.textContent.trim())"); print(tabs); ims=[]; last=None
        for v,y in STEPS:
            if v!=last: await pg.click(f'.tab[data-v={v}]'); await pg.wait_for_timeout(2500 if y is None else 600); last=v
            await pg.evaluate("(y)=>{const s=document.scrollingElement;let e=document.querySelector('main')||s;for(const q of [s,document.body,...document.querySelectorAll('main,#view,.view,.screen')]){try{q.scrollTop=y}catch(e){}}}",y or 0); await pg.wait_for_timeout(1100)
            f=f'/tmp/d{len(ims)}.png'; await pg.screenshot(path=f); ims.append(Image.open(f).convert('RGB'))
        await b.close(); print(er); w,h=ims[0].size; s=.5; k=[i.resize((int(w*s),int(h*s)),Image.LANCZOS) for i in ims]; n=len(k); m=Image.new('RGB',((k[0].width+10)*n,k[0].height),(120,120,120)); [m.paste(i,((k[0].width+10)*j,0)) for j,i in enumerate(k)]; m.save('/home/claude/walk/'+OUT+'.png'); print(m.size)
asyncio.run(main())

"""три линии на «Сегодня» и в «Практиках»: python3 lines.py OUT [light] [w] [h] [down]"""
import asyncio,sys
sys.path.insert(0,'/home/claude/tools'); import hero_route
from playwright.async_api import async_playwright
from PIL import Image
OUT=sys.argv[1]; A=sys.argv[2:]; th='light' if 'light' in A else 'dark'; nums=[int(a) for a in A if a.isdigit()]; W=nums[0] if nums else 390; H=nums[1] if len(nums)>1 else 844; DN='down' in A; PR='pract' in A
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=2,color_scheme=th); pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:300])); pg.on('console',lambda m: er.append(m.text[:200]) if m.type=='error' else None)
        await pg.route('**/*',hero_route.route); await pg.goto('http://127.0.0.2:8797/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.querySelector('#overlay [data-act=o2go]')?.click()"); await pg.wait_for_timeout(800); ims=[]
        if th=='light': await pg.evaluate("()=>{const b=document.createElement('button');b.dataset.act='ui';b.dataset.v='light';document.getElementById('app').appendChild(b);b.click();b.remove()}"); await pg.click('.tab[data-v=today]'); await pg.wait_for_timeout(600)
        for k in (['move','food','mind'] if PR else ['body','food','mind']):
            if PR: 
                await pg.click('.tab[data-v=lib]'); await pg.wait_for_timeout(500); await pg.click(f'.lb[data-v={k}]')
            else: await pg.click(f'.men[data-v={k}]')
            await pg.wait_for_timeout(4200)
            for y in ([0,760] if DN else [0]):
                await pg.evaluate("(y)=>{for(const q of [document.scrollingElement,document.body,...document.querySelectorAll('main,#view,.view,.screen')]){try{q.scrollTop=y}catch(e){}}}",y); await pg.wait_for_timeout(900)
                f=f'/tmp/l{len(ims)}.png'; await pg.screenshot(path=f); ims.append(Image.open(f).convert('RGB'))
            await pg.evaluate("()=>{for(const q of [document.scrollingElement,document.body,...document.querySelectorAll('main,#view,.view,.screen')]){try{q.scrollTop=0}catch(e){}}}")
        await b.close(); print(er[:4]); s=(.8 if len(ims)<4 else .5) if W<600 else .4; k=[i.resize((int(i.width*s),int(i.height*s)),Image.LANCZOS) for i in ims]; m=Image.new('RGB',((k[0].width+12)*len(k)-12,k[0].height),(120,120,120)); [m.paste(i,((k[0].width+12)*j,0)) for j,i in enumerate(k)]; m.save('/home/claude/walk/'+OUT+'.png'); print(m.size)
asyncio.run(main())

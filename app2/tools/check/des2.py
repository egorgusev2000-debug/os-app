"""внутренние экраны: python3 des2.py OUT [light] [ширина]"""
import asyncio,sys
sys.path.insert(0,'/home/claude/tools'); import t,hero_route
from playwright.async_api import async_playwright
from PIL import Image
OUT=sys.argv[1]; th='light' if 'light' in sys.argv else 'dark'; W=int(next((a for a in sys.argv[2:] if a.isdigit()),390))
ACT="(a)=>{const [act,v]=a;const b=document.createElement('button');b.dataset.act=act;b.dataset.v=v;document.getElementById('app').appendChild(b);b.click();b.remove()}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        c=await b.new_context(viewport={'width':W,'height':844},device_scale_factor=2); pg=await c.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)[:200])); ims=[]
        await pg.route('**/*',hero_route.route); await pg.goto('http://127.0.0.2:8797/index.html'); await pg.wait_for_timeout(3000)
        async def shot():
            f=f'/tmp/e{len(ims)}.png'; await pg.screenshot(path=f); ims.append(Image.open(f).convert('RGB'))
        async def act(a,v='',w=1500): await pg.evaluate(ACT,[a,v]); await pg.wait_for_timeout(w)
        async def y(v): await pg.evaluate("(y)=>{for(const q of [document.scrollingElement,document.getElementById('sheet')]){if(q)q.scrollTop=y}}",v); await pg.wait_for_timeout(500)
        await shot(); await pg.evaluate("document.querySelector('#overlay [data-act=o2go]')?.click()"); await pg.wait_for_timeout(700)
        if th=='light': await act('ui','light',600)
        if 'home' in sys.argv: await shot()
        for a in ACTS:
            if a[0]=='y': await y(a[1]); await shot(); continue
            if a[0]=='close': await act('close','',400); continue
            await act(a[0],a[1],a[2] if len(a)>2 else 1500); await shot()
        await b.close(); print(er); w,h=ims[0].size; k=[i.resize((w//2,h//2),Image.LANCZOS) for i in ims]; m=Image.new('RGB',((w//2+10)*len(k),h//2),(120,120,120)); [m.paste(i,((w//2+10)*j,0)) for j,i in enumerate(k)]; m.save('/home/claude/walk/'+OUT+'.png'); print(m.size)
SETS={'a':[('ex','bird_dog',3000),('y',760),('close',),('lib','mind'),('lib','food'),('y',700),('lib','know'),('lib','move'),('mv','ex'),('mv','body',2500)],
 'b':[('lib','move'),('mv','zones'),('mv','course'),('y',600),('tab','progress'),('me','set'),('y',900),('open-s','~p1_7'),('go-s','~p1_7',4500)]}
ACTS=SETS['b' if 'b' in sys.argv else 'a']
asyncio.run(main())

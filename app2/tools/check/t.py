import asyncio,glob,re,sys
from playwright.async_api import async_playwright
OUT='/home/claude/walk/'
css=''
for pk,fam,ws in [('unbounded','Unbounded',[500,600,700]),('golos-text','Golos Text',[400,500,600,700]),('cormorant-garamond','Cormorant Garamond',[500,600])]:
    for sub in ['cyrillic','latin']:
        for w in ws:
            css+="@font-face{font-family:'%s';font-weight:%d;src:url(http://127.0.0.2:8796/%s/files/%s-%s-%d-normal.woff2);unicode-range:%s}\n"%(fam,w,pk,pk,sub,w,'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116' if sub=='cyrillic' else 'U+0000-00FF,U+2000-206F,U+2190-2193')
async def route(r):
    u=r.request.url
    if 'fonts.googleapis' in u: await r.fulfill(body=css,content_type='text/css')
    elif '127.0.0.2' in u: await r.continue_()
    else: await r.abort()
async def page(b,w=390,h=844,scheme='dark'):
    c=await b.new_context(viewport={'width':w,'height':h},color_scheme=scheme,timezone_id='America/Los_Angeles'); pg=await c.new_page(); pg.errs=[]
    pg.on('pageerror',lambda e: pg.errs.append(str(e)[:250])); await pg.route('**/*',route)
    await pg.goto('http://127.0.0.2:8797/index.html'); await pg.wait_for_timeout(2000)
    await pg.evaluate("document.querySelector('#overlay [data-act=o2go]')?.click()"); await pg.wait_for_timeout(1500); return pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        pg=await page(b); await pg.screenshot(path=OUT+'a1.png'); await pg.screenshot(path=OUT+'a1f.png',full_page=True)
        await pg.click('[data-act=pmark][data-v=body]'); await pg.wait_for_timeout(900); await pg.screenshot(path=OUT+'a2.png')
        for k in ['food','mind']:
            if not await pg.query_selector(f'.axm[data-v={k}]'): await pg.click(f'.axh[data-v={k}]'); await pg.wait_for_timeout(200)
            await pg.click(f'.axm[data-v={k}]'); await pg.wait_for_timeout(300)
        await pg.wait_for_timeout(1500); await pg.screenshot(path=OUT+'a3.png')
        await pg.click('.tab[data-v=path]'); await pg.wait_for_timeout(800); await pg.screenshot(path=OUT+'a4.png')
        await pg.click('.lvl-h[data-v="3"]'); await pg.wait_for_timeout(300); await pg.click('.lvl-b summary'); await pg.wait_for_timeout(300); await pg.screenshot(path=OUT+'a5.png',full_page=True)
        print('errs',pg.errs)
        # every week of every level renders; five marks move the line on
        res=await pg.evaluate('''async()=>{const K='os-all-v1';return JSON.parse(localStorage[K]).path}'''); print(res)
        bad=[]
        for l,n in enumerate([4,4,6,6,4],1):
            for w in range(1,n+1):
                await pg.evaluate('''([l,w])=>{const o=JSON.parse(localStorage['os-all-v1']);const d=new Date(),t=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');for(const k of ['body','food','mind'])o.path[k]={lvl:l,wk:w,start:t};o.path.marks={};o.updatedAt=Date.now();localStorage['os-all-v1']=JSON.stringify(o)}''',[l,w])
                await pg.goto('http://127.0.0.2:8797/index.html#today'); await pg.reload(); await pg.wait_for_timeout(350)
                for k in ['body','food','mind']:
                    if not await pg.query_selector(f'.axs[data-k={k}][data-open="1"]'): await pg.evaluate("k=>document.querySelector('.axh[data-v='+k+']').click()",k); await pg.wait_for_timeout(40)
                    t=await pg.inner_text(f'.axs[data-k={k}]')
                    ov=await pg.evaluate("document.documentElement.scrollWidth>innerWidth")
                    if 'undefined' in t or 'NaN' in t or len(t)<60 or ov: bad.append((l,w,k,ov,t[:80]))
                for a in ['pfood','plesson']:
                    if a=='pfood': await pg.evaluate("document.querySelector('.axs[data-k=food][data-open=\"1\"]')||document.querySelector('.axh[data-v=food]').click()")
                    await pg.evaluate("a=>document.querySelector('[data-act='+a+']').click()",a); await pg.wait_for_timeout(40)
                    t=await pg.evaluate("document.querySelector('.sheet,#sheet')?.innerText||''")
                    if len(t)<200 or 'undefined' in t: bad.append((l,w,a,t[:80]))
                    await pg.evaluate("document.querySelector('[data-act=sheet-x],[data-act=sheet-close],.sheet .iconbtn')?.click()")
                if (l,w)in[(2,2),(4,3)]: 
                    await pg.reload(); await pg.wait_for_timeout(1800); await pg.screenshot(path=OUT+f'b{l}.png',full_page=True)
        print('bad',bad,'errs',pg.errs)
        await b.close()
if __name__=='__main__': asyncio.run(main())

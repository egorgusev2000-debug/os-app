import asyncio,sys
sys.path.insert(0,'/home/claude/tools'); import t,base64,io
from PIL import Image
from playwright.async_api import async_playwright
JS=open('/home/claude/tools/sheet.py').read().split("JS='''")[1].split("'''")[0]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        pg=await t.page(b); await pg.wait_for_timeout(1500)
        i,_,y=sys.argv[2].partition('@'); n=int(sys.argv[3]); W=int(sys.argv[4]) if len(sys.argv)>4 else 500
        d=await pg.evaluate(JS,[i,n,float(y) if y else None,W,int(W*1.4)]); Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).save(t.OUT+sys.argv[1]+'.png'); print(pg.errs); await b.close()
asyncio.run(main())

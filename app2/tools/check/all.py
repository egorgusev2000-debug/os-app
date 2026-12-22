import asyncio,sys,base64,io
sys.path.insert(0,'/home/claude/tools'); import t
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
import re
src=open('/home/claude/tools/sheet.py').read(); JS=re.search(r"JS='''(.*?)'''",src,re.S).group(1)
async def main():
    N,W,H,C=4,130,195,3
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); pg=await t.page(b); await pg.wait_for_timeout(1000)
        ids=[i for i in await pg.evaluate("Object.keys(MOVES)")]; a,z=int(sys.argv[2]),int(sys.argv[3]); ids=ids[a:z]; R=-(-len(ids)//C); m=Image.new('RGB',(N*W*C+20,R*H)); d=ImageDraw.Draw(m)
        for k,i in enumerate(ids):
            u=await pg.evaluate(JS,[i,N,None,W,H]); im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))); x,y=(k%C)*(N*W+10),(k//C)*H; m.paste(im,(x,y)); d.text((x+4,y+2),i,fill='yellow')
        m.save(t.OUT+sys.argv[1]+'.png'); print(len(ids),pg.errs); await b.close()
asyncio.run(main())

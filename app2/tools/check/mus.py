# каждая мышца спереди/сбоку/сзади
import asyncio,sys,base64,io,re
sys.path.insert(0,'/home/claude/tools'); import t
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
JS='''async ([list,yaws,W,H])=>{const o=document.createElement('canvas');o.width=W*yaws.length;o.height=H*list.length;const c=o.getContext('2d');
for(let j=0;j<list.length;j++)for(let i=0;i<yaws.length;i++){const def={cam:{yaw:yaws[i],pitch:4},m:list[j].split('+'),kf:[{p:Object.assign({},PZ.STAND,{aL:[2,28,0,0],aR:[2,28,0,0]}),d:1000,a:1}]};
const cv=document.createElement('canvas');cv.style.cssText=`position:fixed;left:0;top:0;width:${W}px;height:${H}px`;document.body.appendChild(cv);
const m=OS3G.mount(cv,def,{paused:true,interactive:false,pad:.03,cine:true,lit:()=>0});for(let q=0;q<80&&!m.ready;q++)await new Promise(r=>setTimeout(r,100));m.setTime(0);c.drawImage(m.drawNow(),i*W,j*H,W,H);m.destroy();cv.remove()} return o.toDataURL('image/jpeg',.9)}'''
async def main():
    L=sys.argv[2:]; W,H=190,330; Y=[0,60,120,180]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); pg=await t.page(b); await pg.wait_for_timeout(1000)
        cols=[]
        for k in range(0,len(L),2):
            u=await pg.evaluate(JS,[L[k:k+2],Y,W,H]); im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))); cols.append(im)
        m=Image.new('RGB',(cols[0].width*2,H*2*((len(cols)+1)//2)))
        for k,i in enumerate(cols): m.paste(i,((k%2)*cols[0].width,(k//2)*H*2)); 
        m.save(t.OUT+sys.argv[1]+'.png'); print(pg.errs); await b.close()
asyncio.run(main())

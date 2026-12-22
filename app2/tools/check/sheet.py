import asyncio,sys
sys.path.insert(0,'/home/claude/tools'); import t
from playwright.async_api import async_playwright
# usage: sheet.py out ids... : 8 frames of each move
JS='''async ([id,n,yaw,W,H])=>{ const def=Object.assign({},id.startsWith('mc_')?{cam:{yaw:25,pitch:4},m:[],kf:[{p:PZ.STAND,d:1000}],floor:false,footlock:false,mc:id.slice(3)}:MOVES[id]); delete def._pr; if(yaw!==null)def.cam={yaw,pitch:5};
 const cv=document.createElement('canvas');cv.style.cssText=`position:fixed;left:0;top:0;width:${W}px;height:${H}px`;document.body.appendChild(cv);
 const m=OS3G.mount(cv,def,{paused:true,interactive:false,pad:.06,cine:true,lit:()=>9,day:window.DAYT?(()=>window.DAYT):undefined}); for(let i=0;i<60&&!m.ready;i++)await new Promise(r=>setTimeout(r,200));
 const pr=OS3D.prep(def); const o=document.createElement('canvas');o.width=W*n;o.height=H;const c=o.getContext('2d');
 for(let i=0;i<n;i++){m.setTime(pr.total*i/n);const d=m.drawNow();c.drawImage(d,i*W,0,W,H)} m.destroy();cv.remove(); return o.toDataURL('image/jpeg',.9)}'''
async def main():
    import base64,io
    from PIL import Image
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        pg=await t.page(b); await pg.wait_for_timeout(1500); ims=[]
        for a in sys.argv[2:]:
            i,_,y=a.partition('@'); d=await pg.evaluate(JS,[i,8,float(y) if y else None,200,300]); ims.append(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))))
        m=Image.new('RGB',(1600,300*len(ims)))
        for k,i in enumerate(ims): m.paste(i,(0,300*k))
        m.save(t.OUT+sys.argv[1]+'.png'); print(pg.errs); await b.close()
asyncio.run(main())

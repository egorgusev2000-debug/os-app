"""выгрузить позы всех упражнений из приложения: python3 ref.py out.json [move ...]"""
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools'); import t,hero_route
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':375,'height':812}); pg=await c.new_page()
        await pg.route('**/*',hero_route.route); await pg.goto('http://127.0.0.2:8797/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("document.querySelector('#overlay [data-act=o2go]')?.click()"); await pg.wait_for_timeout(5000)
        print('поверхность', await pg.evaluate("()=>OS3D.surfOn()"))
        r=await pg.evaluate("""(ids)=>{const o={};const F=['Fp','Fl','Ft','Fn','Fh','FuL','FfL','FwL','FthL','FshL','FaL','FuR','FfR','FwR','FthR','FshR','FaR'],P=['P0','C7','HC','SL','EL','WL','TL','HL','KL','AL','ToeL','HeelL','SR','ER','WR','TR','HR','KR','AR','ToeR','HeelR'];
          for(const id of (ids.length?ids:Object.keys(MOVES))){const d=MOVES[id],pr=OS3D.prep(d),N=32,a=[];for(let i=0;i<N;i++){const m=OS3D.frameModel(pr,pr.total*i/N,d).model.sk;a.push([...F.flatMap(k=>Array.from(m[k])),...P.flatMap(k=>m[k].slice(0,3))].map(v=>+v.toFixed(4)))}
            o[id]={total:pr.total,f:a,a:Array.from({length:32},(_,i)=>{const q=OS3D.sample(pr,pr.total*i/32);return q.a==null?-1:+q.a.toFixed(3)}),kf:(d.kf||[]).map(k=>[k.d||0,k.h||0]),ground:d.ground||'',m:d.m,props:d.props||null}}return o}""",sys.argv[2:])
        json.dump(r,open(sys.argv[1],'w')); print(len(r)); await b.close()
asyncio.run(main())

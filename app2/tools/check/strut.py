# выпрямляет руки в упорах: ищет наклон корпуса и высоту таза, при которых локоть почти прямой, а стопы, колени и кисти на месте
import asyncio,sys,json; sys.path.insert(0,'/home/claude/tools'); import t
from playwright.async_api import async_playwright
PL={k:None for k in 'cat_cow bird_dog thread_needle quad_neck kick_through scap_pushup plank_tap pushup bear yoga_flow_a yoga_flow_p reverse_table crab_reach'.split()}
import os
HZ=['down_dog','glute_bridge','kegel_bridge','pil_shoulder_bridge','rev_crunch','wall_bridge','ninety_ninety','diamond_raise']
F='/home/claude/app/new/strut.json'; ON=sys.argv[1:]
if ON: PL={k:v for k,v in PL.items() if k in ON}; HZ=[k for k in HZ if k in ON]
JS=r'''([PL,HZ])=>{const s=(a,b)=>a.map((v,i)=>v-b[i]),d=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],l=a=>Math.hypot(...a),ang=(A,B,C)=>180-Math.acos(Math.max(-1,Math.min(1,d(s(A,B),s(C,B))/l(s(A,B))/l(s(C,B)))))*57.2958;
const model=(p,def)=>{const D=Object.assign({},def,{kf:[{p,d:1000}],footlock:false});delete D._pr;const b=OS3D.frameModel(OS3D.prep(D),0,D).model.sk;return b};
const nm=(f,x0,st)=>{let n=x0.length,S=[x0.slice()];for(let i=0;i<n;i++){const y=x0.slice();y[i]+=st[i];S.push(y)}let F=S.map(f);for(let it=0;it<220;it++){const o=F.map((v,i)=>i).sort((a,b)=>F[a]-F[b]);S=o.map(i=>S[i]);F=o.map(i=>F[i]);const c=x0.map((_,k)=>S.slice(0,n).reduce((a,y)=>a+y[k],0)/n),at=q=>c.map((v,k)=>v+q*(S[n][k]-v));let r=at(-1),fr=f(r);if(fr<F[0]){const e=at(-2),fe=f(e);if(fe<fr){S[n]=e;F[n]=fe}else{S[n]=r;F[n]=fr}}else if(fr<F[n-1]){S[n]=r;F[n]=fr}else{const q=at(.5),fq=f(q);if(fq<F[n]){S[n]=q;F[n]=fq}else for(let i=1;i<=n;i++){S[i]=S[i].map((v,k)=>(v+S[0][k])/2);F[i]=f(S[i])}}}return S[0]};
const out={},log=[];
for(const id in PL){const def=MOVES[id];for(let i=0;i<def.kf.length;i++){const k=def.kf[i];const p=k.p,b=model(p,def),pl=['L','R'].filter(q=>p['H'+q]&&p['H'+q].t&&p['H'+q].t[1]<8),r0=p.r.slice(),o0=(p.o||[0,0,0]).slice(),nk=(p.nk||[0,0,0]).slice();if(!pl.length){log.push(id+' '+i+' нет упора');continue}
 const em=Math.max(...pl.map(q=>ang(b['S'+q],b['E'+q],b['W'+q])));if(em<11||em>92){log.push(id+' '+i+' не трогаю '+Math.round(em));continue}
 const kn=['L','R'].map(q=>ang(b['H'+q],b['K'+q],b['A'+q]));const mk=x=>Object.assign({},p,{r:[r0[0],r0[1]+x[0],r0[2]+x[2]],o:[o0[0],o0[1]+x[1],o0[2]],nk:[nk[0],nk[1],nk[2]]});
 const f=x=>{const m=model(mk(x),def);let c=.10*((x[0]/4)**2+(x[1]/9)**2+(x[2]/4)**2);pl.forEach(q=>{const e=ang(m['S'+q],m['E'+q],m['W'+q]);c+=((e-7)/12)**2;const dw=s(m['W'+q],b['W'+q]);c+=(Math.hypot(dw[0],dw[2])/1.5)**2});['L','R'].forEach((q,j)=>{{const da=s(m['A'+q],b['A'+q]);c+=(Math.hypot(da[0],da[2])/2.5)**2+(da[1]/3)**2}c+=0+.7*(l(s(m['K'+q],b['K'+q]))/(b['K'+q][1]<16?2.2:14))**2+(Math.max(0,Math.abs(ang(m['H'+q],m['K'+q],m['A'+q])-kn[j])-4)/10)**2});return c};
 let x=[0,0,0],fx=f(x);for(const st of [[4,-8,3],[8,-22,4],[-5,-14,5],[6,14,-4]]){let y=nm(f,[0,0,0],st);y=nm(f,y,[2,4,-2]);const fy=f(y);if(fy<fx){x=y;fx=fy}}const m=model(mk(x),def),e=q=>Math.round(ang(m['S'+q],m['E'+q],m['W'+q])),e0=q=>Math.round(ang(b['S'+q],b['E'+q],b['W'+q]));
 (out[id]=out[id]||{})[i]=x.map(v=>+v.toFixed(2));log.push(id+' '+i+' локти '+pl.map(q=>e0(q)+'→'+e(q)).join(' ')+' сдвиг '+x.map(v=>v.toFixed(1)).join(',')+' цена '+f(x).toFixed(2)+' стопа '+l(s(m.AL,b.AL)).toFixed(1)+' кол '+l(s(m.KL,b.KL)).toFixed(1))}}
const H={};for(const id of HZ){const def=MOVES[id];const ks=def.kf.map(k=>k.p).filter(p=>p.HL||p.HR);const mv=(p,x)=>{const q=Object.assign({},p);['HL','HR'].forEach(h=>{if(p[h]&&p[h].t&&p[h].t[1]<9){const sg=h==='HL'?1:-1;q[h]=Object.assign({},p[h],{t:[p[h].t[0]+sg*x[0],p[h].t[1],p[h].t[2]+x[1]]})}});return q};
 const f=x=>{let c=.02*(x[0]**2)/4+.004*x[1]**2/4;ks.forEach(p=>{const m=model(mv(p,x),def);['L','R'].forEach(q=>{if(!p['H'+q]||!p['H'+q].t||p['H'+q].t[1]>=9)return;const e=ang(m['S'+q],m['E'+q],m['W'+q]);c+=((e-9)/14)**2/ks.length;const t=mv(p,x)['H'+q].t;c+=(l(s(m['W'+q],model(p,def)['W'+q]))>60?9:0)})});return c};
 const x=nm(f,[0,0],[3,id==='diamond_raise'||id==='ninety_ninety'?-14:6]);H[id]=x.map(v=>+v.toFixed(1));log.push('кисти '+id+' '+H[id]+' цена '+f([0,0]).toFixed(1)+'→'+f(x).toFixed(2)+' '+ks.map(p=>{const m=model(mv(p,x),def);return Math.round(ang(m.SL,m.EL,m.WL))}).join('/'))}
return [out,H,log]}'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await t.page(b); await pg.wait_for_timeout(500); o,h,l=await pg.evaluate(JS,[PL,HZ]); print('\n'.join(l)); old=json.load(open('/tmp/strut_old.json')) if ON else [{},{}]; old[0].update(o); old[1].update(h); old[0].pop('down_dog',None); json.dump(old,open(F,'w')); await b.close()
asyncio.run(main())

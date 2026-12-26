"""python3 build.py [имя ...]  -> clips_live.json (дополняет)"""
import sys; sys.path.insert(0,"/home/claude/vid"); sys.path.insert(0,'/home/claude/fit'); from fit import *
from specs import SPEC
C=calib(); OUT=15
def ease(n): x=np.linspace(0,1,n); return x
def contacts(a,rf,cs,n):
    """cs: 'WL WR ToeL!' (! = всегда на месте, без знака — когда человек реально опирается)"""
    P=a['P']; con={}; rest={}
    names=[c.strip('!~') for c in cs.split()]; 
    for c in names:
        p=rf['P'][c]; v=np.linalg.norm(np.roll(p,-1,0)-p,axis=1); lo=p[:,1]<p[:,1].min()+3; q=p[lo&(v<=np.percentile(v[lo],70)+1e-6)]; rest[c]=np.median(q if len(q) else p,axis=0)
    fl=np.min([P[c][:,1]-rest[c][1] for c in names],axis=0) if names else np.zeros(n)
    for c in cs.split():
        k=c.strip('!~'); w=np.ones(n)
        if '!' not in c: h=P[k][:,1]-fl-rest[k][1]; w=gaussian_filter1d(np.clip((13-h)/6,0,1),1.,mode='nearest')
        con[k]=(w,np.broadcast_to(rest[k],(n,3)).copy())
    return con,rest
def align2(s2,F,rf,sp):
    af=sp.get('af')
    if not af: return align(s2,F,rf,sp.get('mir'),wj=sp.get('wj'))
    n=len(s2['P']['P0']); q=slice(int(af[0]*n),max(int(af[0]*n)+2,int(af[1]*n))); a=align(dict(P={k:v[q] for k,v in s2['P'].items()}),{k:v[q] for k,v in F.items()},rf,sp.get('mir'),wj=sp.get('wj')); G,m,sc=a['G'],a['mir'],a['sc']
    PP=flipP(s2['P']) if m else s2['P']; FF=flipR(F) if m else F; a['P']={k:(v*sc)@G.T for k,v in PP.items()}; a['F']={k:G@v for k,v in FF.items()}
    A=np.stack([a['P'][k]-a['P']['P0'] for k in AJ],1); B_=np.stack([rf['P'][k]-rf['P']['P0'] for k in AJ],1); a['ph']=((A[:,None]-B_[None])**2).sum((-1,-2)).argmin(1); return a
def seam(F,n):
    """замыкаем круг: берём начало и конец, где поза и скорость ближе всего, остаток расхождения плавно раздаём по концу круга"""
    Q=np.stack([Ro.from_matrix(F[k]).as_quat() for k in NAMES],1); ang=lambda i,j:2*np.arccos(np.clip(np.abs((Q[i]*Q[j]).sum(-1)),0,1)).sum()
    best=(1e9,0,n)
    for i in range(0,max(1,int(n*.22))):
        for j in range(int(n*.7),n-1):
            e=ang(i,j)+.7*(ang(i+1,j+1) if j+1<n else 1)+.3*(ang(i-1,j-1) if i else ang(i,j)) - .004*(j-i)
            if e<best[0]: best=(e,i,j)
    return best[1],best[2]
def close(H,M):
    """последние M кадров мягко доворачиваются к первому"""
    n=len(H['r']); M=min(M,n-2); w=np.zeros(n); x=np.linspace(0,1,M+1)[1:]; w[n-M:]=x*x*(3-2*x)*(1-.5/M)
    for k in NAMES:
        R=Ro.from_matrix(H[k]); nx=R[n-1]*Ro.from_rotvec((R[n-2].inv()*R[n-1]).as_rotvec()*.6+(R[0].inv()*R[1]).as_rotvec()*.4); d=(nx.inv()*R[0]).as_rotvec(); H[k]=(R*Ro.from_rotvec(d[None]*w[:,None])).as_matrix()
    nx=H['r'][n-1]+(H['r'][n-1]-H['r'][n-2])*.6+(H['r'][1]-H['r'][0])*.4; H['r']=H['r']+(H['r'][0]-nx)[None]*w[:,None]; return H
def symstart(G,part=.3):
    """поза, с которой меняем сторону, — ровно посередине: тогда правая и левая половина стыкуются без скачка"""
    S0={k:G[k][:1] for k in NAMES}; M0=slerpF(S0,flipR(S0),np.full((1,1),.5)); n=len(G['p']); m=max(3,int(n*part)); x=np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/m,0,1); w=1-x*x*(3-2*x)
    for k in NAMES: d=(Ro.from_matrix(S0[k][0]).inv()*Ro.from_matrix(M0[k][0])).as_rotvec(); G[k]=(Ro.from_matrix(G[k])*Ro.from_rotvec(d[None]*w[:,None])).as_matrix()
    return G
def make(name,sp,dbg=True):
    rf=ref(sp.get('ref',name)); parts=sp['src'] if isinstance(sp['src'],list) else [sp['src']]; al=[]
    for q in parts:
        nm,t0,t1=q if isinstance(q,tuple) else (q,None,None); s=src(nm); f=s['fps']; T0=float(np.load(f'/home/claude/sam3d/out/{nm}.npz')['t0']); i0=0 if t0 is None else max(0,int(round((t0-T0)*f))); i1=None if t1 is None else int(round((t1-T0)*f))+1
        for d in('P',): s[d]={k:gaussian_filter1d(v,sp.get('sm',1.),axis=0,mode='nearest') for k,v in s[d].items()}
        s['R']=np.stack([smoothR(s['R'][:,j],sp.get('sm',1.)) if j in BJ.values() else s['R'][:,j] for j in range(127)],1)
        F=bonesrc(s,C); s2=dict(P={k:v[i0:i1] for k,v in s['P'].items()}); F={k:v[i0:i1] for k,v in F.items()}; a=align2(s2,F,rf,sp); a['fps']=f; al.append(a)
    if len(al)>1:   # куски одного движения: общий поворот от первого, части идут подряд
        A={'P':{k:np.concatenate([x['P'][k] for x in al]) for k in al[0]['P']},'F':{k:np.concatenate([x['F'][k] for x in al]) for k in NAMES},'ph':np.concatenate([x['ph'] for x in al]),'err':max(x['err'] for x in al),'mir':[x['mir'] for x in al],'fps':al[0]['fps']}
    else: A=al[0]
    F={k:A['F'][k] for k in NAMES}; P=A['P']; n=len(F['p'])
    if sp.get('sym'):
        G=flipR(F); F=slerpF(F,G,np.full((n,1),.5)); Q=flipP(P); P={k:(P[k]+Q[k])/2 for k in P if k in Q}
    if sp.get('arms'):   # берём работу рук относительно грудной клетки, корпус и ноги — из техники упражнения (с долей живого покачивания)
        T0=F['t']; r0=rf['R']; ph=A['ph']; k_=sp['arms']
        new={k:smoothR(r0[k][ph],1.5) for k in ('p','l','t','n','h','thL','shL','ftL','thR','shR','ftR')}
        for k in ('p','l','t','n','h'): m0=meanR(F[k]); d=(Ro.from_matrix(np.broadcast_to(m0,F[k].shape).copy()).inv()*Ro.from_matrix(F[k])).as_rotvec()*k_; new[k]=(Ro.from_matrix(new[k])*Ro.from_rotvec(d)).as_matrix()
        for k in ('uaL','faL','haL','uaR','faR','haR'): new[k]=new['t']@Ro.from_euler('x',sp.get('armrx',0),degrees=True).as_matrix()@np.einsum('nji,njk->nik',T0,F[k])
        F.update(new)
    if 'phm' in sp: A['ph']=np.round(np.linspace(sp['phm'][0],sp['phm'][1],n)).astype(int)%32
    # кости, которые берём из проверенной позы упражнения (например ноги, если у человека на ролике они стоят иначе)
    for k in sp.get('keep','').split():
        for q in ([k] if k in NAMES else [k+'L',k+'R']): F[q]=(rf['R'][q][A['ph']] if sp.get('kph') is None else np.repeat(rf['R'][q][sp['kph']][None],n,0)).copy(); F[q]=smoothR(F[q],1.5) if sp.get('kph') is None else F[q]
    if sp.get('armsref'):   # руки держим как в технике упражнения, но относительно живого корпуса
        for k in ('uaL','faL','haL','uaR','faR','haR'): F[k]=F['t']@smoothR(np.einsum('nji,njk->nik',rf['R']['t'],rf['R'][k])[A['ph']],1.5)
    A['P']=P; con,rest=contacts(A,rf,sp['con'],n)
    if 'fixP0' in sp: con['P0']=(np.tile(np.array(sp['fixP0'],float),(n,1)),np.broadcast_to(np.median(rf['P']['P0'],axis=0),(n,3)).copy())
    if 'P0at' in sp: con['P0']=(np.full((n,3),3.),np.stack([np.linspace(a_,b_,n) if a_!=b_ else np.full(n,float(a_)) for a_,b_ in zip(*sp['P0at'])],1))
    for k,w in sp.get('pin',{}).items(): con[k]=(np.tile(np.array(w,float),(n,1)),np.broadcast_to(np.median(rf['P'][k],axis=0),(n,3)).copy())
    if 'P0y' in sp:   # высота таза: ритм живого человека, размах — как в правильной технике
        y=P['P0'][:,1]-P[sp.get('P0r','AL')][:,1]; y=(y-y.min())/max(y.max()-y.min(),1e-6); lo,hi=sp['P0y']; z=rf['P']['P0'][:,2]; con['P0']=(np.tile(np.array(sp.get('P0w',(1.,1.,.2)),float),(n,1)),np.stack([0*y,lo+(hi-lo)*y,0*y+np.median(z)],1))
    # корень: по опорам; если их нет — как в прежней позе
    F['r']=np.zeros((n,3)); 
    for s_,g in(('L',1),('R',-1)): F['s'+s_]=np.broadcast_to(np.array([17.*g,-4,1]),(n,3)).copy()
    o={k:v.numpy().astype(float) for k,v in fkT(T_(np.stack([F[k] for k in NAMES],1)),torch.zeros(n,3)).items()}; num=np.zeros((n,3)); den=np.full((n,1),1e-3)
    for k,(w,t) in con.items(): w=w if w.ndim==2 else w[:,None]*np.ones(3); w=w.mean(1,keepdims=True); num+=(t-o[k])*w; den+=w
    F['r']=gaussian_filter1d(num/den,1.,axis=0,mode='nearest')
    for k in('haL','haR'):   # ладонь на полу лежит так же, как в проверенной позе; свободная кисть — живая, но без вывихов
        s_=k[-1]; H=np.einsum('nji,njk->nik',F['fa'+s_],F[k]); v=Ro.from_matrix(H).as_rotvec(); m=np.linalg.norm(v,axis=1,keepdims=True); L=(Ro.from_matrix(F['fa'+s_])*Ro.from_rotvec(v*np.minimum(1,.8/np.maximum(m,1e-6)))).as_matrix()
        if 'W'+s_ in con: t=meanR(rf['R'][k]); w=con['W'+s_][0]; w=w if w.ndim==1 else w.mean(1); L=(Ro.from_matrix(L)*Ro.from_rotvec((Ro.from_matrix(L).inv()*Ro.from_matrix(np.broadcast_to(t,L.shape).copy())).as_rotvec()*w[:,None])).as_matrix()
        F[k]=L
    for s_ in 'LR':   # стопа на полу — тоже
        if 'Toe'+s_ in con or 'Heel'+s_ in con or 'A'+s_ in con:
            c=con.get('Toe'+s_,con.get('Heel'+s_,con.get('A'+s_))); k='ft'+s_; t=meanR(rf['R'][k]); L=F[k]; F[k]=(Ro.from_matrix(L)*Ro.from_rotvec((Ro.from_matrix(L).inv()*Ro.from_matrix(np.broadcast_to(t,L.shape).copy())).as_rotvec()*(c[0] if c[0].ndim==1 else c[0].mean(1))[:,None])).as_matrix()
    # цикл
    kind=sp.get('loop','cyc'); f=A['fps']
    if kind=='cyc' and sp.get('seam',1):
        i_,j_=seam(F,n); sl=slice(i_,j_); F={k:v[sl] for k,v in F.items()}; con={k:(w[sl],t[sl]) for k,(w,t) in con.items()}; n=j_-i_
    if kind=='cyc': dur=n/f/sp.get('speed',1.); N=int(round(dur*OUT)); ti=np.arange(N)*n/N
    else:  # туда и обратно с задержками: h0 внизу, h1 вверху; скорость у края плавно падает до нуля
        go=(n-1)/f/sp.get('speed',1.); h0,h1=sp.get('hold',(.4,.8)); m=int(round(go*OUT)); e=(1-np.cos(np.pi*np.linspace(0,1,m)))/2; e=.55*e+.45*np.linspace(0,1,m); 
        dr=lambda h,x0,x1:np.linspace(x0,x1,max(2,int(h*OUT)))[1:-1]
        tl=np.concatenate([e*(n-1),dr(h1,n-1,n-1),e[::-1]*(n-1),dr(h0,0,0)]); ti=gaussian_filter1d(tl,2.5,mode='wrap'); N=len(ti); dur=N/OUT
    if kind=='cyc':
        E={k:np.concatenate([F[k],F[k][:1]]) for k in NAMES}; ti=np.clip(ti,0,n-1); 
    G=resample(F,ti)
    if kind=='cyc': G['r']=np.stack([np.interp(ti,np.arange(n),F['r'][:,c]) for c in range(3)],1); G=close(G,int(max(5,.3*N))); r0=G['r']
    if sp.get('both'): G=symstart(G)
    it=lambda v:np.stack([np.interp(ti,np.arange(n),v[:,c]) for c in range(v.shape[1])],1); con={k:(np.interp(ti,np.arange(n),w) if w.ndim==1 else it(w),it(t)) for k,(w,t) in con.items()}; r0=G['r'] if kind=='cyc' else it(F['r'])
    if kind=='cyc':   # мягкий стык: последние кадры перетекают в начало
        b=sp.get('blend',4); 
    low={k:float(v)-.4 for k,v in {j:rf['P'][j][:,1].min() for j in('P0','C7','HC','KL','KR','EL','ER','WL','WR','ToeL','ToeR','HeelL','HeelR')}.items()}; low.update(sp.get('low',{}))
    H=solve(G,rf,con,r0,W=sp.get('W'),low=low,cyc=True,it=sp.get('it',420),smooth=sp.get('smooth',1.),verbose=name if dbg else '')
    print('   сходство см',round(A['err'],1),'зеркало',A['mir'],'длит с',round(dur,1),'кадров',N); H['sr']=OUT
    # усилие мышц по ходу движения: как в проверенной позе, к которой сейчас ближе всего тело
    if sp.get('act',1):
        o=fk(H); o['P0']=H['r']; Kj=['ER','EL','WL','WR','KL','KR','AL','AR','P0']; X=np.stack([o[k] for k in Kj],1); Y=np.stack([rf['P'][k] for k in Kj],1); X=X-X.mean(1,keepdims=True); Y=Y-Y.mean(1,keepdims=True); ph=(((X[:,None]-Y[None])**2).sum((-1,-2))).argmin(1); ac=np.array(rf['raw']['a'])[ph]; H['act']=gaussian_filter1d(ac,3,mode='wrap')
    return H,int(dur*1000)
if __name__=='__main__':
    f='/home/claude/fit/clips_live.json'; O=json.load(open(f)) if os.path.exists(f) else {}; L=[]; want=sys.argv[1:] or list(SPEC)
    for nm in want:
        H,ms=make(nm,SPEC[nm]); 
        if SPEC[nm].get('both'):   # вторая сторона — отражение первой
            Q=flipR({k:H[k] for k in NAMES}); Q['r']=H['r']*[-1,1,1]; Q['sL'],Q['sR']=H['sL'],H['sR']; H={**{k:np.concatenate([H[k],Q[k]]) for k in NAMES+['r','sL','sR']},'sr':OUT,**({'act':np.tile(H['act'],2)} if 'act' in H else {})}; ms*=2
        O[nm]=pack(H,ms); O[nm].update({'a':[int(round(x*100)) for x in H['act']]} if 'act' in H else {}); O[nm]['hold']=int(any(c[0]=='W' for c in SPEC[nm]['con'].split())); L.append(H)
    json.dump(O,open(f,'w')); 
    from vr import stick; stick('fit',L,yaw=SPEC[want[0]].get('view',-.9))

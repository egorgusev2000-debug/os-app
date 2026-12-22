"""Перенос записи живого движения (CMU mocap, BVH) на скелет «Оси»: 17 костей, стопы и ладони закреплены на полу."""
import numpy as np, json, base64
from bvh import load
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
SC=None
B=dict(sb=[0,7,-2],lum=14,tho=27,neck=10,sh=[17,-4,1],ua=29,fa=25,hand=15,th=45,sn=43,hw=9,toe=[0,-6.5,17],heel=[0,-6.5,-5])
TL=np.array([[0,-1,0],[1,0,0],[0,0,1.]]); TR=np.array([[0,1,0],[-1,0,0],[0,0,1.]])
NAMES=['p','l','t','n','h','uaL','faL','haL','thL','shL','ftL','uaR','faR','haR','thR','shR','ftR']
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def minrot(a,b):
    a,b=unit(np.array(a,float)),unit(np.array(b,float)); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def frame(up,front):
    y=unit(up); z=front-y*(front*y).sum(-1,keepdims=True); z=unit(z); x=np.cross(y,z); return np.stack([x,y,z],-1)
def ap(R,v): return np.einsum('nij,j->ni',R,np.array(v,float)) if np.ndim(v)==1 else np.einsum('nij,nj->ni',R,v)
def smoothR(R,s):
    q=Ro.from_matrix(R).as_quat()
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0: q[i]*=-1
    return Ro.from_quat(unit(gaussian_filter1d(q,s,axis=0))).as_matrix()
def retarget(f,a,b,fps=30,headpitch=0,turn=True,sm=1.2):
    J,R,P,sr=load(f+'.bvh',int(round(120/fps))); off={j['n']:j['off'] for j in J}
    i0,i1=max(2,int(a*sr)),int(b*sr); R={k:v[i0:i1] for k,v in R.items()}; P={k:v[i0:i1] for k,v in P.items()}; n=len(P['Hips']); F={}
    # разворот так, чтобы человек в среднем смотрел на нас
    z=ap(R['Hips'],[0,0,1]).mean(0); yaw=np.arctan2(z[0],z[2]) if turn else 0; Y=Ro.from_euler('y',-yaw).as_matrix()
    R={k:Y@v for k,v in R.items()}; P={k:v@Y.T for k,v in P.items()}
    leg=np.linalg.norm(off['LeftLeg'])+np.linalg.norm(off['LeftFoot']); sc=(B['th']+B['sn'])/leg
    F['p']=R['Hips']; F['l']=R['Spine']; F['t']=R['Spine1']; F['n']=R['Neck1']; F['h']=R['Head']@Ro.from_euler('x',headpitch,degrees=True).as_matrix()
    for S,s,T in(('Left','L',TL),('Right','R',TR)):
        ua=R[S+'Arm']@T; fa=R[S+'ForeArm']@T; 
        du,df=-ua[:,:,1],-fa[:,:,1]; bend=df-du*(du*df).sum(-1,keepdims=True); lb=np.linalg.norm(bend,axis=-1,keepdims=True); w=np.clip((lb-.12)/.25,0,1)
        F['ua'+s]=frame(-du,unit(bend+1e-9)*w+ua[:,:,2]*(1-w)); bu=du-df*(du*df).sum(-1,keepdims=True); F['fa'+s]=frame(-df,-unit(bu+1e-9)*w+fa[:,:,2]*(1-w))
        ha=R[S+'Hand']@T; q0=Ro.from_matrix(F['fa'+s]); q1=Ro.from_matrix(ha); d=(q0.inv()*q1).as_rotvec(); m=np.linalg.norm(d,axis=-1,keepdims=True); d*=np.minimum(1,.7/np.maximum(m,1e-6))*.8; F['ha'+s]=(q0*Ro.from_rotvec(d)).as_matrix()
        dt=ap(R[S+'UpLeg'],unit(off[S+'Leg'])); ds=ap(R[S+'Leg'],unit(off[S+'Foot'])); kb=ds-dt*(ds*dt).sum(-1,keepdims=True); lk=np.linalg.norm(kb,axis=-1,keepdims=True); w=np.clip((lk-.08)/.2,0,1)
        F['th'+s]=frame(-dt,-unit(kb+1e-9)*w+ap(R[S+'UpLeg'],[0,0,1])*(1-w)); kt=dt-ds*(ds*dt).sum(-1,keepdims=True); F['sh'+s]=frame(-ds,unit(kt+1e-9)*w+ap(R[S+'Leg'],[0,0,1])*(1-w))
        F['ft'+s]=R[S+'Foot']
        sp=np.linalg.norm(np.gradient(P[S+'ToeBase'],axis=0),axis=-1)+np.linalg.norm(np.gradient(P[S+'Foot'],axis=0),axis=-1); hh=P[S+'Foot'][:,1]; q=sp+ (hh-hh.min())*.1; sel=np.argsort(q)[:max(6,n//5)]
        zf=ap(F['ft'+s],[0,0,1])[sel]; pit=np.median(np.degrees(np.arcsin(zf[:,1]))); F['ft'+s]=F['ft'+s]@Ro.from_euler('x',pit,degrees=True).as_matrix()
        up=ap(F['ft'+s],[1,0,0])[sel]; rl=np.median(np.degrees(np.arcsin(up[:,1]))); F['ft'+s]=F['ft'+s]@Ro.from_euler('z',-rl,degrees=True).as_matrix()
        rel=np.einsum('nji,njk->nik',R['Spine1'],R[S+'Shoulder']); o=np.array([B['sh'][0]*(1 if s=='L' else -1),B['sh'][1]+4,B['sh'][2]]); F['s'+s]=ap(rel,o)-[0,4,0]
    for k in NAMES: F[k]=smoothR(F[k],sm if k[:2] in('ha','ft') else sm*.7)
    F['r']=gaussian_filter1d(P['Hips'].copy(),sm*.7,axis=0)*sc; F['r']-= [F['r'][:,0].mean(),0,F['r'][:,2].mean()]
    F['sr']=sr; F['src']={k:P[k]*sc for k in P}; return F
def fk(F):
    r=F['r']; o={}; SB=r+ap(F['p'],B['sb']); L1=SB+ap(F['l'],[0,B['lum'],0]); C7=L1+ap(F['t'],[0,B['tho'],0])
    for s,g in(('L',1),('R',-1)):
        S=C7+ap(F['t'],F['s'+s]); E=S-F['ua'+s][:,:,1]*B['ua']; W=E-F['fa'+s][:,:,1]*B['fa']; T=W-F['ha'+s][:,:,1]*B['hand']
        H=r+ap(F['p'],[B['hw']*g,0,0]); K=H-F['th'+s][:,:,1]*B['th']; A=K-F['sh'+s][:,:,1]*B['sn']; o.update({'S'+s:S,'E'+s:E,'W'+s:W,'T'+s:T,'H'+s:H,'K'+s:K,'A'+s:A,'toe'+s:A+ap(F['ft'+s],B['toe']),'heel'+s:A+ap(F['ft'+s],B['heel'])})
    return o
def ik(F,s,tgt,kind):
    o=fk(F); a,b,l1,l2=(o['H'+s],'th'+s,B['th'],B['sn']) if kind=='leg' else (o['S'+s],'ua'+s,B['ua'],B['fa']); c='sh'+s if kind=='leg' else 'fa'+s
    v=tgt-a; d=np.clip(np.linalg.norm(v,axis=-1,keepdims=True),8,(l1+l2)*.9985); u=unit(v); sg=1 if kind=='leg' else -1
    pole=(F[b][:,:,2]+F[c][:,:,2])*sg; pole=unit(pole-u*(pole*u).sum(-1,keepdims=True)); ca=(l1*l1+d*d-l2*l2)/(2*l1*d); sa=np.sqrt(np.clip(1-ca*ca,0,1)); K=a+u*ca*l1+pole*sa*l1; A=a+u*d
    F[b]=frame(a-K,F[b][:,:,2]*.02+pole*sg); F[c]=frame(K-A,F[c][:,:,2]*.02+pole*sg)
def ground(F,mode='stand',hands=False,treadmill=False,air=False):
    """высота по полу, затем стопы (и ладони) закрепляются там, где человек реально стоял"""
    n=len(F['r']); 
    if treadmill:
        x=np.arange(n); 
        for a in(0,2): k=np.polyfit(x,F['r'][:,a],1); F['r'][:,a]-=np.polyval(k,x)
    for it in range(2):
        o=fk(F); low=np.minimum.reduce([o['toeL'][:,1],o['heelL'][:,1],o['toeR'][:,1],o['heelR'][:,1]]+([o['WL'][:,1]-1,o['WR'][:,1]-1] if hands else []))-3
        F['r'][:,1]-= np.percentile(low,20) if air else gaussian_filter1d(low,3)
    if treadmill: return F
    o=fk(F); pts=[('leg','A',s,o['A'+s],np.minimum(o['toe'+s][:,1],o['heel'+s][:,1])-3) for s in 'LR']+([('arm','W',s,o['W'+s],o['W'+s][:,1]-4) for s in 'LR'] if hands else [])
    for kind,_,s,p,h in pts:
        sp=gaussian_filter1d(np.linalg.norm(np.gradient(p,axis=0),axis=-1),2)*F['sr']; on=(sp<14)&(h<(6 if kind=='leg' else 9)); t=p.copy(); w=np.zeros(n); i=0; runs=[]
        while i<n:
            if on[i]:
                j=i
                while j<n and on[j]: j+=1
                if j-i>5: runs.append((i,j))
                i=j
            else: i+=1
        m=[]
        for x,y in runs:
            if m and x-m[-1][1]<5: m[-1]=(m[-1][0],y)
            else: m.append((x,y))
        anchor=np.zeros((n,3)); 
        for x,y in m: c=np.median(p[x:y],axis=0); anchor[x:y]=c-p[x:y]; w[x:y]=1
        # между опорами поправка плавно переходит от одной к другой
        idx=np.where(w>0)[0]
        if len(idx)==0: continue
        for c in range(3): anchor[:,c]=np.interp(np.arange(n),idx,anchor[idx,c])
        t=p+gaussian_filter1d(anchor,2.5,axis=0); ik(F,s,t,kind)
    return F
def loop(F,k,extra=0):
    """k кадров перехода: конец мягко перетекает в начало"""
    n=len(F['r']); m=n-k; w=(.5-.5*np.cos(np.pi*(np.arange(k)+1)/(k+1))); G={}
    for q in NAMES:
        a=Ro.from_matrix(F[q][m:]); b=Ro.from_matrix(F[q][:k]); G[q]=F[q][:m].copy(); G[q][:k]=(a*Ro.from_rotvec((a.inv()*b).as_rotvec()*w[:,None])).as_matrix()
    for q in('r','sL','sR'): G[q]=F[q][:m].copy(); G[q][:k]=F[q][m:]*(1-w[:,None])+F[q][:k]*w[:,None]
    G['sr']=F['sr']; return G
def best(F,lo,hi,k):
    """лучшая длина цикла: где поза и скорость совпадают с началом"""
    X=np.concatenate([F[q].reshape(len(F['r']),-1) for q in NAMES if q!='h'],1); e=[(np.abs(X[m:m+k]-X[:k]).mean(),m) for m in range(lo,min(hi,len(X)-k))]; return min(e)
def crop(F,a,b): return {k:(v[a:b] if isinstance(v,np.ndarray) else v) for k,v in F.items() if k!='src'}
def rs(F,n2,sp=1.):
    """пересэмплирование цикла до n2 кадров"""
    n=len(F['r']); x=np.arange(n+1); y=np.arange(n2)*n/n2; G={}
    for q in NAMES: M=np.concatenate([F[q],F[q][:1]]); G[q]=Slerp(x,Ro.from_matrix(M))(y).as_matrix()
    for q in('r','sL','sR'): M=np.concatenate([F[q],F[q][:1]]); G[q]=np.stack([np.interp(y,x,M[:,c]) for c in range(3)],1)
    G['sr']=F['sr']*n2/n; return G
def pack(F,ms):
    n=len(F['r']); Q=np.stack([Ro.from_matrix(F[k]).as_quat() for k in NAMES],1)
    for k in range(17):
        for i in range(1,n):
            if Q[i,k]@Q[i-1,k]<0: Q[i,k]*=-1
    V=np.concatenate([np.round(Q*32000).reshape(n,-1),np.round(F['r']*100),np.round(F['sL']*100),np.round(F['sR']*100)],1).astype('<i2')
    return dict(n=n,ms=int(ms),d=base64.b64encode(V.tobytes()).decode())
def check(name,F):
    o=fk(F); s=[]
    for q in 'LR': v=np.linalg.norm(np.diff(o['A'+q],axis=0),axis=-1)*F['sr']; h=np.minimum(o['toe'+q][:,1],o['heel'+q][:,1])[1:]; s.append(round(float(np.median(v[h<4.5])) if (h<4.5).any() else -1,1))
    j=max(float(np.abs(np.diff(np.concatenate([F[k],F[k][:1]]),axis=0)).max()) for k in NAMES)
    print(name,'кадров',len(F['r']),'стопы скользят см/с',s,'макс. шаг',round(j,2),'пол',round(float(min(o['toeL'][:,1].min(),o['heelL'][:,1].min(),o['toeR'][:,1].min())),1))

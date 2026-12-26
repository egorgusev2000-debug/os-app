"""Живое движение -> фигура «Оси». Вход: скелет человека по кадрам ролика (SAM 3D Body) и прежняя поза упражнения (опоры: где ладони, стопы, колени).
Выход: клип в формате приложения. Повороты берём у живого человека, опоры держим на месте, движение сглаживаем."""
import sys,json,numpy as np; sys.path.insert(0,'/home/claude/mc')
from rt import *
import torch; torch.set_num_threads(1)
REF=json.load(open('/home/claude/src/ref.json'))
RP=['P0','C7','HC','SL','EL','WL','TL','HL','KL','AL','ToeL','HeelL','SR','ER','WR','TR','HR','KR','AR','ToeR','HeelR']
def ref(m):
    a=np.array(REF[m]['f']); n=len(a); R=a[:,:153].reshape(n,17,3,3); P=a[:,153:].reshape(n,21,3); return dict(R={k:R[:,i] for i,k in enumerate(NAMES)},P={k:P[:,i] for i,k in enumerate(RP)},total=REF[m]['total'],raw=REF[m])
K70=dict(SL=[5],SR=[6],EL=[7],ER=[8],HL=[9],HR=[10],KL=[11],KR=[12],AL=[13],AR=[14],ToeL=[15,16],HeelL=[17],ToeR=[18,19],HeelR=[20],WR=[41],WL=[62],HC=[3,4],C7=[69])
def src(name,a=0,b=None):
    z=np.load(f'/home/claude/sam3d/out/{name}.npz'); k=z['keypoints_3d'][a:b]; P={q:k[:,i].mean(1)*100 for q,i in K70.items()}
    P['nose']=k[:,0]*100; P['earL'],P['earR']=k[:,3]*100,k[:,4]*100
    # кисть: 21 точка на руку (по 4 на палец, запястье последнее); берём основания и концы пальцев
    for s,o in(('R',21),('L',42)): h=k[:,o:o+21]*100; P['hand'+s]=h; P['T'+s]=h.mean(1)
    P['P0']=(P['HL']+P['HR'])/2; return dict(P=P,J=z['joint_coords'][a:b]*100,R=np.diag([1.,-1,-1])@z['joint_rotations'][a:b].astype(float),fps=float(z['fps']))
def fr2(x,y):  # ось x главная
    x=unit(x); z=unit(np.cross(x,y)); return np.stack([x,np.cross(z,x),z],-1)
def meanR(R,w=None):
    M=(R*(1 if w is None else w[:,None,None])).sum(0); u,_,v=np.linalg.svd(M); return u@np.diag([1,1,np.linalg.det(u@v)])@v
def geo(P,s,limb):
    """рамка кости по изгибу локтя или колена, вес = насколько сустав согнут"""
    if limb in('ua','fa'): A,B_,C=P['S'+s],P['E'+s],P['W'+s]; sg=1
    else: A,B_,C=P['H'+s],P['K'+s],P['A'+s]; sg=-1
    u,f=unit(B_-A),unit(C-B_)
    if limb in('ua','th'): b=f-u*(u*f).sum(-1,keepdims=True); up=-u; fr=sg*b
    else: b=u-f*(u*f).sum(-1,keepdims=True); up=-f; fr=-sg*b
    return frame(up,unit(fr+1e-9)),np.linalg.norm(b,axis=-1)
BJ=dict(p=1,l=35,t=37,n=110,h=113,thL=2,shL=3,ftL=4,thR=18,shR=19,ftR=20,uaL=75,faL=76,haL=78,uaR=39,faR=40,haR=42)
import os,glob,pickle
def calib():
    f='/home/claude/fit/cal.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    A={k:[] for k in BJ}
    for n in('stand1','stand2'):
        s=src(n); P=s['P']; up=unit(P['C7']-(P['AL']+P['AR'])/2); hx=P['HL']-P['HR']; sx=P['SL']-P['SR']
        F=dict(p=frame(up,np.cross(unit(hx),up)),l=frame(up,np.cross(unit(hx+sx),up)),t=frame(up,np.cross(unit(sx),up)))
        ex=unit(P['earL']-P['earR']); F['n']=frame(up,np.cross(unit(sx),up)); F['h']=frame(up,np.cross(ex,up))
        for q in 'LR':
            F['ft'+q]=frame(up,P['Toe'+q]-P['Heel'+q]); d=P['W'+q]-P['E'+q]; F['ha'+q]=frame(-d,F['t'][:,:,2])
        for k,v in F.items(): A[k].append(np.einsum('nji,njk->nik',s['R'][:,BJ[k]],v))
    C={k:meanR(np.concatenate(v)) for k,v in A.items() if v}
    # руки и ноги: по всем роликам, там где сустав согнут
    X={k:([],[]) for k in('ua','fa','th','sh')}
    for f_ in glob.glob('/home/claude/sam3d/out/*.npz'):
        s=src(os.path.basename(f_)[:-4])
        for q in 'LR':
            for k in X:
                G,w=geo(s['P'],q,k); M=np.einsum('nji,njk->nik',s['R'][:,BJ[k+q]],G); C.setdefault('_'+k+q,[]).append((M,np.clip((w-.35)/.3,0,1)))
    for k in list(C):
        if k[0]=='_':
            M=np.concatenate([a for a,_ in C[k]]); w=np.concatenate([b for _,b in C[k]]); R0=meanR(M,w)
            for _ in range(4): e=np.degrees(np.arccos(np.clip((np.einsum('nij,ij->n',M,R0)-1)/2,-1,1))); R0=meanR(M,w*(e<np.percentile(e[w>.1],70)))
            C[k[1:]]=R0; print('калибровка',k[1:],'согнутых',int((w>.5).sum()),'разброс°',round(float(np.median(e[w>.5])),1)); del C[k]
    pickle.dump(C,open(f,'wb')); return C
def bonesrc(s,C):
    """повороты наших 17 костей в осях камеры"""
    P,R=s['P'],s['R']; F={}
    for k in BJ:
        if k in C: F[k]=R[:,BJ[k]]@C[k]
    for q in 'LR':
        for k in('ua','fa','th','sh'):   # направление точно по суставам, вращение из модели
            A,B_={'ua':('S','E'),'fa':('E','W'),'th':('H','K'),'sh':('K','A')}[k]; d=unit(P[B_+q]-P[A+q]); F[k+q]=frame(-d,F[k+q][:,:,2])
    return F
def kabsch(A,B,w=None):
    H=(A*(1 if w is None else w[...,None])).reshape(-1,3).T@B.reshape(-1,3); u,_,v=np.linalg.svd(H); d=np.sign(np.linalg.det(v.T@u.T)); return v.T@np.diag([1,1,d])@u.T
AJ=['P0','C7','SL','SR','EL','ER','WL','WR','HL','HR','KL','KR','AL','AR','HC']
def flipP(P):
    o={}
    for k,v in P.items():
        q=k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in 'LR' and k not in('KNL',) and k!='HC' else k; o[q]=v*np.array([-1,1,1])
    return o
def flipR(F):
    M=np.diag([-1.,1,1]); o={}
    for k,v in F.items():
        q=k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in 'LR' and len(k)>1 else k
        o[q]=(M@v@M if v is not None and v.ndim==3 else (v*np.array([-1,1,1]) if v is not None else None))
    return o
def align(s,F,rf,mir=None,yawonly=False,wj=None):
    """один постоянный поворот камеры для всего ролика: чтобы человек лёг на прежнюю позу упражнения"""
    P=s['P']; best=None
    leg=np.median(np.linalg.norm(P['HL']-P['KL'],axis=1)+np.linalg.norm(P['KL']-P['AL'],axis=1)+np.linalg.norm(P['HR']-P['KR'],axis=1)+np.linalg.norm(P['KR']-P['AR'],axis=1))/2; sc=88/leg
    B_=np.stack([rf['P'][k] for k in AJ],1); B0=B_-B_[:,:1]; W=np.ones(len(AJ)); 
    if wj: W=np.array([wj.get(k,1) for k in AJ])
    for m in((0,1) if mir is None else (mir,)):
        PP=flipP(P) if m else P; A=np.stack([PP[k] for k in AJ],1)*sc; A0=A-A[:,:1]
        for y0 in (0,90,180,270):
            G=Ro.from_euler('y',y0,degrees=True).as_matrix()@np.diag([1.,-1,-1])
            for it in range(12):
                X=A0@G.T; D=(((X[:,None]-B0[None])**2).sum(-1)*W).sum(-1); ph=D.argmin(1); G=kabsch(A0,B0[ph],np.broadcast_to(W,A0.shape[:2]))
            e=float(np.sqrt(D.min(1)/W.sum()).mean())
            if best is None or e<best[0]-1e-6: best=(e,m,G,ph)
    e,m,G,ph=best; PP=flipP(P) if m else P; FF=flipR(F) if m else F
    P2={k:(v*sc)@G.T for k,v in PP.items()}; F2={k:(G@v if v is not None and v.ndim==3 else (v@G.T if v is not None else None)) for k,v in FF.items()}
    return dict(P=P2,F=F2,err=e,mir=m,G=G,ph=ph,sc=sc)

def slerpF(A,B_,w):
    G={}
    for k in NAMES: a=Ro.from_matrix(A[k]); b=Ro.from_matrix(B_[k]); G[k]=(a*Ro.from_rotvec((a.inv()*b).as_rotvec()*w)).as_matrix()
    return G
def resample(F,t_new):
    """кубическая интерполяция поворотов по времени (кадры могут идти в любом порядке, туда и обратно)"""
    from scipy.interpolate import CubicSpline
    n=len(F['p']); x=np.arange(n); G={}
    for k in NAMES:
        q=Ro.from_matrix(F[k]).as_quat()
        for i in range(1,n):
            if q[i]@q[i-1]<0: q[i]*=-1
        G[k]=Ro.from_quat(unit(CubicSpline(x,q)(t_new))).as_matrix()
    return G
T_=lambda a:torch.tensor(np.asarray(a),dtype=torch.float32)
def rvm(v):
    a=torch.sqrt((v*v).sum(-1)+1e-12)[...,None,None]; K=torch.zeros(v.shape[:-1]+(3,3)); x,y,z=v[...,0],v[...,1],v[...,2]
    K=torch.stack([torch.zeros_like(x),-z,y,z,torch.zeros_like(x),-x,-y,x,torch.zeros_like(x)],-1).reshape(v.shape[:-1]+(3,3))
    return torch.eye(3)+torch.sin(a)/a*K+(1-torch.cos(a))/(a*a)*K@K
IX={k:i for i,k in enumerate(NAMES)}
def fkT(R,r):
    A=lambda k,v:R[:,IX[k]]@torch.tensor(v,dtype=torch.float32); o={'P0':r}; SB=r+A('p',B['sb']); L1=SB+A('l',[0.,B['lum'],0]); C7=L1+A('t',[0.,B['tho'],0]); o['C7']=C7; HB=C7+A('n',[0.,B['neck'],0]); o['HC']=HB+A('h',[0,10.,2])
    for s,g in(('L',1.),('R',-1.)):
        S=C7+A('t',[17*g,-4.,1.]); E=S+A('ua'+s,[0,-29.,0]); W=E+A('fa'+s,[0,-25.,0]); T=W+A('ha'+s,[0,-15.,0]); H=r+A('p',[9.*g,0,0]); K=H+A('th'+s,[0,-45.,0]); Q=K+A('sh'+s,[0,-43.,0])
        o.update({'S'+s:S,'E'+s:E,'W'+s:W,'T'+s:T,'H'+s:H,'K'+s:K,'A'+s:Q,'Toe'+s:Q+A('ft'+s,[0,-6.5,17]),'Heel'+s:Q+A('ft'+s,[0,-6.5,-5])})
    return o
def solve(F,rf,con,root0,W=None,low=None,cyc=True,it=500,smooth=1.,posw=None,verbose=''):
    """F: повороты (n кадров). con: {точка:(вес[n],цель[n,3])}. low: {точка:мин. высота}. Возвращает F с корнем."""
    n=len(F['p']); R0=T_(np.stack([F[k] for k in NAMES],1)); wb=torch.ones(17); 
    for k,v in dict(p=1.5,l=1.,t=1.5,n=.7,h=1.).items(): wb[IX[k]]=v
    for k,v in (W or {}).items():
        for q in ([k] if k in IX else [k+'L',k+'R']): wb[IX[q]]=v
    d=torch.zeros(n,17,3,requires_grad=True); r=torch.tensor(np.asarray(root0),dtype=torch.float32,requires_grad=True); opt=torch.optim.Adam([{'params':[d],'lr':.03},{'params':[r],'lr':.6}])
    C={k:(T_(w)[:,None] if np.ndim(w)==1 else T_(w),T_(t)) for k,(w,t) in con.items()}; sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,it,eta_min=0.0008)
    def dd(x):
        if cyc: return torch.roll(x,1,0)-2*x+torch.roll(x,-1,0)
        return x[:-2]-2*x[1:-1]+x[2:]
    for i in range(it):
        opt.zero_grad(); R=R0@rvm(d); o=fkT(R,r); L=(((R-R0)**2).sum((-1,-2))*wb).mean()*60
        for k,(w,t) in C.items(): L=L+((o[k]-t)**2*w).sum(-1).mean()*.5
        if low:
            for k,h in low.items(): L=L+(torch.relu(h-o[k][:,1])**2).mean()*.6
        for s in 'LR':
            for a,b,g in(('ua','fa',1.),('th','sh',-1.)):
                u,f=R[:,IX[a+s]],R[:,IX[b+s]]; L=L+((u[:,:,0]-f[:,:,0])**2).sum(-1).mean()*25
                L=L+(torch.relu(.03-g*(u[:,:,2]*-f[:,:,1]).sum(-1))**2).mean()*300     # не переразгибать
        L=L+smooth*(dd(R)**2).sum((-1,-2)).mean()*60+smooth*(dd(r)**2).sum(-1).mean()*.25
        if posw is not None: L=L+((r-T_(root0))**2*T_(posw)).sum(-1).mean()
        L.backward(); opt.step(); sch.step()
    G={k:R[:,i].detach().numpy().astype(float) for k,i in IX.items()}
    for k in NAMES: G[k]=Ro.from_matrix(G[k]).as_matrix()
    G['r']=r.detach().numpy().astype(float); 
    for s,g in(('L',1),('R',-1)): G['s'+s]=np.broadcast_to(np.array([17.*g,-4,1]),(n,3)).copy()
    o2={k:v.detach().numpy() for k,v in fkT(R,r).items()}
    if verbose: print(verbose,'кадров',n,'опоры, ошибка см:',{k:round(float(np.sqrt((((o2[k]-t)**2)*(w if np.ndim(w)==2 else w[:,None])).sum()/max((w if np.ndim(w)==2 else w[:,None]*np.ones(3)).sum()/3,1e-6))),2) for k,(w,t) in con.items()},'отклонение°',{k:round(float(np.degrees(np.linalg.norm(d[:,IX[k]].detach().numpy(),axis=1)).mean())) for k in('p','t','uaL','faL','thL','shL')})
    return G

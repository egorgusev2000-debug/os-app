import bpy,sys,pickle,re,time,numpy as np,cv2; sys.path.insert(0,'/home/claude/anat')
from warp import ss,sk
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from mathutils.bvhtree import BVHTree
from mathutils import Vector
t0=time.time(); say=lambda *a:print('%5.0fs'%(time.time()-t0),*a,flush=True)
use=pickle.load(open('left.pkl','rb')); D=np.load('__D.npz'); DP=D['P'].reshape(-1,3).astype(float); DN=D['N'].reshape(-1,3).astype(float); DF=D['IDX'].reshape(-1,3).astype(int); DUV=D['UV'].reshape(-1,2).astype(float); nD=len(DP); DW=np.zeros((nD,17))
for k in range(4): np.add.at(DW,(np.arange(nD),D['BI'].reshape(-1,4)[:,k].astype(int)),D['BW'].reshape(-1,4)[:,k])
# группы мышц приложения
G=[('chest','pectoralis major|pectoralis minor'),('delts','Clavicular part of left deltoid|Acromial part'),('rearDelts','Spinal part of left deltoid'),('biceps','biceps brachii'),('brachialis','brachialis|coracobr'),('triceps','triceps brachii|anconeus'),('forearms','carpi|digitorum (superf|prof)|pollicis|palmaris|pronator|supinator|indicis|extensor digit(orum|i minimi)#|brachioradialis'),
('traps','trapezius'),('rhomboids','rhomboid'),('lats','latissimus'),('rotator','infraspinatus|teres|supraspinatus|subscap'),('erectors','iliocostalis|longissimus (thor)|spinalis thor|rotator|multif|serratus posterior|lumbar|interspin|[Ss]pinalis#'),('abs','rectus abdominis'),('obliques','oblique'),('serratus','serratus anterior|intercostal|subclav|transversus thor|levatores'),
('glutes','gluteus maximus'),('abductors','gluteus (medius|minimus)|tensor fasc|piriformis|gemellus|obturator|quadratus fem'),('hipflex','iliacus|psoas|pectineus'),('sartorius','sartorius'),('quads','vastus|rectus femoris'),('hams','biceps femoris|semitend|semimem'),('adductors','adductor|gracilis'),('calves','gastrocnemius|soleus|plantaris|popliteus'),('tibialis','tibialis'),('shinExt','extensor (digitorum|hallucis) longus|fibularis|flexor (digitorum|hallucis) longus|accessorius|digitorum brevis'),
('neckFlex','sternocleido|longus (colli|capitis)|digastric'),('neckSide','scalen|levator scap'),('neckExt','splenius|semispinalis|longissimus c|obliquus cap|rectus capitis|cervic')]
TEND='tract|tendon|alba|retinac'
def gid(k):
    if re.search(TEND,k): return 60
    if re.search('external oblique|internal oblique',k): return 1+[g[0] for g in G].index('obliques')
    for i,(n,r) in enumerate(G):
        if re.search(r,k): return i+1
    return 61  # кость
names=list(use); g=np.array([gid(k) for k in names]); say([names[i] for i in range(len(names)) if g[i]==61 and 'vert' not in names[i] and 'rib' not in names[i]])
ARM=re.compile('biceps brachii|triceps brachii|brachialis|brachioradialis|coracobr|anconeus|carpi|digitorum (superf|prof)|pollicis|palmaris|pronator|supinator|indicis|humerus|radius|ulna|retinaculum|extensor digit(orum|i minimi)#')
LEG=re.compile('vastus|femoris|semi(tend|memb)|gracilis|sartorius|adductor|gastroc|soleus|tibia|fibula|patella|longus#.*(hall)|digitorum longus|hallucis longus|calcaneal|popliteus|femur|tract')
# косые закрывают прямую мышцу живота: убираем их над ней, чтобы были видны «кубики»
ra=[use[k][0] for k in names if 'rectus abdominis' in k][0]
def rimit(y): 
    s=np.abs(ra[:,1,None]-y)<1.2; return None
yy=np.arange(ra[:,1].min(),ra[:,1].max(),1.); lim=np.array([ra[np.abs(ra[:,1]-y)<1.5][:,0].max() for y in yy]); lim=np.convolve(np.pad(lim,2,mode='edge'),np.ones(5)/5,'valid'); fr=np.array([ra[np.abs(ra[:,1]-y)<1.5][:,2].min() for y in yy])
def sub(cond):
    V=[];F=[];M=[];n=0
    for i,k in enumerate(names):
        if not cond(k): continue
        v,f=use[k]
        if 'oblique' in k:
            c=v[f].mean(1); inn=(c[:,0]<np.interp(c[:,1],yy,lim)-.6)&(c[:,2]>np.interp(c[:,1],yy,fr)-1)&(c[:,1]>yy[0]-3)&(c[:,1]<yy[-1]+1); f=f[~inn]
        V.append(v);F.append(f+n);M+= [i]*len(f);n+=len(v)
    return np.vstack(V),np.vstack(F),np.array(M)
TRUNKONLY=lambda k:not ARM.search(k) and not re.search('gastroc|soleus|tibia|fibula|patella|longus#.*hall',k)
def bvh(s): return BVHTree.FromPolygons(s[0].tolist(),s[1].tolist()),s
RG={'arm':bvh(sub(lambda k:ARM.search(k) or 'eltoid' in k or re.search('pectoralis major|latiss|teres',k))),'leg':bvh(sub(lambda k:LEG.search(k) or re.search('glute|fasciae|iliacus|psoas|pectin|hip bone|oblique|rectus abd',k))),'trunk':bvh(sub(TRUNKONLY)),'mix':bvh(sub(lambda k:not re.search('gastroc|soleus|tibia|fibula|patella|longus#.*hall',k)))}
say('bvh')
# --- сварка вершин и подробная сетка
def weld(P):
    q=np.round(P*50).astype(np.int64); _,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); return i,inv.ravel()
i0,inv=weld(DP); X=DP[i0]; XW=DW[i0]; F=inv[DF]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
def adj(F,n):
    a=np.concatenate([F[:,0],F[:,1],F[:,2]]);b=np.concatenate([F[:,1],F[:,2],F[:,0]]); M=coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,a])),(n,n)).tocsr(); M.data[:]=1; return diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M,M
def normals(P,F):
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P)
    for k in range(3): np.add.at(N,F[:,k],fn)
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
A1,_=adj(F,len(X))
# где анатомия, где кожа (голова, кисти, стопы)
def region(P,W):
    x=np.abs(P[:,0]); m=np.ones(len(P))
    m*=1-ss(.35,.85,W[:,4]); 
    # граница на шее: под челюстью и по линии волос
    m*=1-ss(-.6,1.6,P[:,1]-np.interp(P[:,2],[-10,-3,2,7],[157.5,157.5,153.5,151.5]))
    for s in('L','R'):
        w=(P-sk['W'+s])@((sk['W'+s]-sk['E'+s])/np.linalg.norm(sk['W'+s]-sk['E'+s])); on=np.linalg.norm(P-sk['W'+s],axis=1)<30; m*=np.where(on&(P[:,1]<112),1-ss(-4.5,-.5,w),1)
    m*=ss(8.5,14.5,P[:,1]); m*=1-(1-ss(1.2,3.6,x))*(1-ss(84.5,90,P[:,1]))*(P[:,1]>76); return m
m0=region(X,XW)
S=X.copy()
for it in range(16):
    for lam in(.6,-.62): S=S+lam*m0[:,None]*(A1@S-S)
S=X*(1-m0[:,None])+S*m0[:,None]
def subdiv(P,F,ex):
    e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel()+len(P); n=len(F); a,b,c=i[:n],i[n:2*n],i[2*n:]
    F2=np.vstack([np.stack([F[:,0],a,c],1),np.stack([a,F[:,1],b],1),np.stack([c,b,F[:,2]],1),np.stack([a,b,c],1)]); return np.vstack([P,(P[u[:,0]]+P[u[:,1]])/2]),F2,[np.vstack([x,(x[u[:,0]]+x[u[:,1]])/2]) for x in ex]
Pf,Ff,(Wf,Xf)=S,F,(XW,X)
for _ in range(2):
    Pf,Ff,(Wf,Xf)=subdiv(Pf,Ff,(Wf,Xf)); A,_=adj(Ff,len(Pf)); Pf=Pf+.5*(A@Pf-Pf)
n=len(Pf); N=normals(Pf,Ff); A,Adj=adj(Ff,n); mf=region(Xf,Wf); say('fine',n,len(Ff))
# --- лучи
hit=np.full(n,np.nan); lab=np.zeros(n,np.uint8); part=np.full(n,-1); idx=np.where(mf>.001)[0]
arm=(Wf[:,[5,6,7,11,12,13]].sum(1)); leg=Wf[:,[8,9,10,14,15,16]].sum(1); up=3.4
sgn=np.where(Pf[:,0]<0,-1.,1.)
for i in idx:
    s=sgn[i]; p=Pf[i]; q=N[i]; nn=Vector((q[0]*s,q[1],q[2])); o=Vector((p[0]*s,p[1],p[2])); kind='arm' if arm[i]>.8 else 'mix' if arm[i]>.12 else 'leg' if leg[i]>.6 else 'trunk'; u=1.7 if kind=='mix' else up
    T,sb=RG[kind]; h=T.ray_cast(o+nn*u,-nn,u+4)
    if h[0] is None: continue
    hit[i]=u-h[3]; m=sb[2][h[2]]; part[i]=m; lab[i]=g[m]
say('rays',np.isnan(hit[idx]).mean())
# у паховой/подмышечной складки луч может попасть не туда
bad=((np.abs(Pf[:,0])<.55)&(N[:,2]<-.1)&(Pf[:,1]>88)&(Pf[:,1]<112))|np.isnan(hit)|(np.abs(hit)>3.0); hv=np.where(bad,0,hit); w=(~bad).astype(float)
for rnd,(it,th) in enumerate(((70,1.1),(45,.8),(45,.75))):
    w=(~bad).astype(float); lo=np.where(bad,0,hit)*w; lw=w.copy()
    for _ in range(it): lo=A@lo; lw=A@lw
    lo=lo/np.maximum(lw,1e-6); d=np.where(bad,0,hit-lo); nb=(d<-th)|(d>1.5); gr=nb.astype(float)
    for _ in range(4): gr=A@gr
    bad=bad|(gr>.12); say('ямки',nb.sum(),bad[idx].mean())
h=np.where(bad,0,hit); w=(~bad).astype(float)
for _ in range(40): h=np.where(bad,A@h,h); w=np.where(bad,A@w,w)
h=np.where(bad,h/np.maximum(w,1e-3),hit)
for _ in range(400): h=np.where(bad,A@h,h)
# метки в ямках берём у соседей
known=~bad&(part>=0); src=np.where(known)[0]; q=np.where((mf>.001)&~known)[0]; _,ii=cKDTree(Pf[src]).query(Pf[q]); part[q]=part[src[ii]]; lab[q]=lab[src[ii]]
pickle.dump(dict(Pf=Pf,Ff=Ff,N=N,Wf=Wf,Xf=Xf,mf=mf,h=h,bad=bad,lab=lab,part=part,names=names,g=g,G=[x[0] for x in G],S=S,X=X,F=F,i0=i0,inv=inv),open('ray.pkl','wb')); say('saved')

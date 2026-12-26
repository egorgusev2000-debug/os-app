import pickle,re,numpy as np,sys; sys.path.insert(0,'/home/claude/anat'); from scipy.sparse import coo_matrix,diags
from warp import ss,sk,frame,mc
def load():
    R=pickle.load(open('/home/claude/anat/ray.pkl','rb')); Ff=R['Ff']; n=len(R['Pf'])
    a=np.concatenate([Ff[:,0],Ff[:,1],Ff[:,2]]);b=np.concatenate([Ff[:,1],Ff[:,2],Ff[:,0]]); M=coo_matrix((np.ones(2*len(a),np.float32),(np.r_[a,b],np.r_[b,a])),(n,n)).tocsr(); M.data[:]=1; R['M']=M; R['A']=(diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M).astype(np.float32)
    # чистка меток: большинство среди соседей
    lp=R['part'].copy(); u=np.unique(lp); best=np.full(n,-1.,np.float32); new=lp.copy(); A=R['A']
    for q in u:
        x=(lp==q).astype(np.float32)
        for _ in range(7): x=A@x
        c=x>best; best[c]=x[c]; new[c]=q
    R['part']=new; R['lab']=np.where(new<0,0,R['g'][new]).astype(np.uint8); return R
def mx(M,x): return np.maximum(x,np.maximum.reduceat(x[M.indices],M.indptr[:-1]))
def normals(P,F):
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.stack([np.bincount(F.ravel(),np.repeat(fn[:,k],3),len(P)) for k in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def surface(R,gain=1.3,keep=.8,close=2):
    A,M,mf=R['A'],R['M'],R['mf']; h=R['h'].astype(np.float32); Pf=R['Pf']; ay=Pf[:,1]
    for _ in range(close): h=mx(M,h)
    for _ in range(close): h=-mx(M,-h)
    lo=h.copy()
    for _ in range(420): lo=A@lo
    hi=np.clip(h-lo,-.8,1.0); fine=hi
    for _ in range(3): fine=.5*fine+.5*(A@fine)
    G=R['G']; ab=(R['lab']==1+G.index('abs')).astype(np.float32)
    for _ in range(12): ab=A@ab
    # бороздки по границам мышц: расстояние до границы (~0.17 см на шаг)
    p=R['part']; F=R['Ff']; e=np.zeros(len(p),bool); 
    for i,j in((0,1),(1,2),(2,0)): d=p[F[:,i]]!=p[F[:,j]]; e[F[d,i]]=1; e[F[d,j]]=1
    b=e.astype(np.float32)
    for _ in range(5): b=A@b
    b1=e.astype(np.float32)
    for _ in range(2): b1=A@b1
    nk2=ss(137,143,ay)*ss(18,13.5,np.abs(Pf[:,0])); R['nk2']=nk2; R['line']=np.clip(b1/np.percentile(b1[e],60),0,1)*(1-.72*nk2)      # узкая линия ровно по границе мышц
    b=b/np.percentile(b[e],70); b=np.clip(b,0,1.2); R['edge']=b
    q=e.astype(np.float32)
    for _ in range(26): q=np.maximum(A@q,e*.9)
    pf=np.clip(1-q/max(np.percentile(q[e],50),1e-6),0,1)*(p>=0); pf=pf*pf*(3-2*pf)      # брюшко: насколько далеко от краёв
    for _ in range(6): pf=A@pf
    R['belly']=pf
    neck=ss(146.5,151.5,ay)*ss(13.5,7,np.abs(Pf[:,0])); kl=keep*(1-.92*neck)
    H=(np.clip(lo,-2.2,2.2)*kl+fine*(gain+.45+.8*ab)*(1-.6*neck)-(.20*b*(1-.6*nk2)+.10*R['line'])*(1-.55*neck)+.17*pf*(1-.8*neck)*(1-.5*nk2))*mf; P=Pf+R['N']*H[:,None]
    glu=np.isin(R['lab'],[1+G.index('glutes')]).astype(np.float32)
    for _ in range(4): glu=A@glu
    for _ in range(14): P=P+(.6*glu*(b<.35))[:,None]*(A@P-P)
    j=((mf>0)&(mf<1))|(neck>.05); j=j.astype(np.float32)
    for _ in range(4): j=A@j
    for _ in range(5): P=P+(.45*j)[:,None]*(A@P-P)
    return P,H,hi
def tof(P,W,s,a,b): A,B=sk[a+s],sk[b+s]; d=B-A; return ((P-A)@d)/(d@d)
def paint(R,P):
    """id подсветки, сухожильность, волокна, впадины"""
    A,G,lab,part=R['A'],R['G'],R['lab'],R['part']; W=R['Wf']; n=len(P); Q=R['Pf']; x,y,z=np.abs(Q[:,0]),Q[:,1],Q[:,2]; ix=lambda s:1+G.index(s)
    ID=lab.copy(); ID[R['mf']<.35]=0; back=R['N'][:,2]<-.1
    t=((lab>=60)).astype(np.float32); 
    lat=np.isin(lab,[ix('lats'),ix('erectors'),60,61,ix('rotator')])&back&(y>95)&(y<121)&(x<9.5)
    fas=ss(1.4,-1.4,x-9.0*np.clip(1-(y-97)/25,0,1))*lat; t=np.maximum(t,fas*.85)
    ID[lat&(x<5.4)&(x<1.2+6*np.clip((123-y)/10,0,1))]=ix('erectors')
    tr=(lab==ix('traps'))|((lab>=60)&back&(y>118)&(y<150)&(x<6)); EX={'trapMid':len(G)+1,'pelvic':len(G)+2,'feet':len(G)+3,'trapLow':len(G)+4}
    ID[tr&back&(y<142.5)&(y>129)]=EX['trapMid']; ID[tr&back&(y<=129)]=EX['trapLow']; ID[tr&(y>=142.5)]=ix('traps')
    ID[(y<92)&(y>76)&(x<4.2)&(R['mf']<.9)]=EX['pelvic']; ID[(y<4.2)&(R['Xf'][:,1]<4.2)&(R['N'][:,1]<-.2)]=EX['feet']
    ID[(ID==ix('neckFlex'))&(z>0)&(x<np.interp(y,[142,152],[1.2,3.4]))]=33
    up=(lab>=60)&(y>141.5)&(x>2.2)&(x<15.5)&(Q[:,1]-140.5>.0)&(R['N'][:,1]>.12); ID[up]=ix('traps'); t[up]=0
    tr_=np.array([('tract' in R['names'][q]) if q>=0 else False for q in part]); t[tr_]=.45
    # сухие концы мышц
    for s in 'LR':
        sd=(Q[:,0]>=0) if s=='L' else (Q[:,0]<0)
        fa=tof(Q,W,s,'E','W'); th=tof(Q,W,s,'H','K'); sh=tof(Q,W,s,'K','A'); ua=tof(Q,W,s,'S','E')
        for nm,c,a,b,m in(('forearms',fa,.55,.95,.8),('calves',sh,.46,.66,.95),('tibialis',sh,.55,.85,.85),('shinExt',sh,.6,.9,.8),('quads',th,.84,.97,.8),('hams',th,.82,1.0,.75),('biceps',ua,.84,.97,.7),('triceps',ua,.8,.98,.7),('sartorius',th,.86,1.02,.6),('adductors',th,.7,.95,.6)):
            k=sd&(lab==ix(nm)); t[k]=np.maximum(t[k],m*ss(a,b,c[k]))
    k=lab==ix('abs'); t[k]=np.maximum(t[k],.0)
    for _ in range(4): t=A@t
    t=np.where(ID==0,0,t)
    # волокна: координата поперёк хода мышцы
    use=pickle.load(open('/home/claude/anat/left.pkl','rb')); nm=R['names']; c=np.zeros(n,np.float32); a=np.zeros(n,np.float32); X=Q.copy(); X[:,0]=x
    S=lambda k:np.array([sk[k][0],sk[k][1],sk[k][2]]); Hm=S('SL')+.42*(S('EL')-S('SL')); fan=[('pectoralis',S('SL')+.28*(S('EL')-S('SL'))+[0,0,2]),('latissimus',S('SL')+.12*(S('EL')-S('SL'))),('eltoid',Hm+[1.5,0,1.]),('trapezius',np.array([15.5,145,-3.])),('gluteus maximus',S('HL')+.22*(S('KL')-S('HL'))+[5,0,-2]),('gluteus medius',S('HL')+[5,-1,0]),('infraspin|teres',S('SL')+[3,0,-1]),('serratus ant',np.array([13,134,-10.]))]
    for q in np.unique(part[part>=0]):
        k=part==q; v=use[nm[q]][0]; o=v.mean(0); _,_,E=np.linalg.svd(v-o,full_matrices=False); p=X[k]
        f=[f for r,f in fan if re.search(r,nm[q])]
        if f:
            d=p-f[0]; dc=o-f[0]; dc/=np.linalg.norm(dc); up=E[2]; e=np.cross(up,dc); e/=np.linalg.norm(e); c[k]=np.arctan2(d@e,d@dc)*14; a[k]=np.linalg.norm(d,axis=1)
        elif 'oblique' in nm[q]:
            e=np.array([-.62,.78,0]) if 'external' in nm[q] else np.array([.62,.78,0]); s=p[:,0]*np.where(z[k]>0,1,1)+0; u=np.arctan2(p[:,0],p[:,2]+2)*13; c[k]=.80*p[:,1]-.60*u; a[k]=.8*u+.6*p[:,1]
        elif 'rectus abd' in nm[q]: c[k]=p[:,0]; a[k]=p[:,1]
        else:
            d=p-o; r=np.hypot(d@E[1],d@E[2]).mean(); c[k]=np.arctan2(d@E[2],d@E[1])*r; a[k]=d@E[0]
    N=normals(P,R['Ff']); L=lambda q,m:None
    q=P.astype(np.float32); cav=[]
    for m in(6,40,160):
        while L is None: pass
        q=P.astype(np.float32)
        for _ in range(m): q=A@q
        cav.append(((q-P)*N).sum(1))
    ao=np.clip(1-1.9*np.clip(cav[0],0,.3)-.62*np.clip(cav[1],0,.8)-.22*np.clip(cav[2],0,2),.12,1)
    fc=np.clip(1-3.4*np.clip(cav[0],0,.3)-1.15*np.clip(cav[1],0,.8)-.16*np.clip(cav[2],0,2),.10,1); ao=np.where(R['mf']<.2,.10+.90*fc,ao); ao=ao+(1-ao)*.45*R['nk2']*(R['mf']>=.2)
    return ID,EX,t,c,a,ao,N,cav

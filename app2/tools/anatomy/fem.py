import numpy as np; from scipy.spatial import cKDTree; from shape import *
NIP=130.
def female(R):
    a=np.load('__D.npz'); b=np.load('W__D.npz'); d,i=cKDTree(b['UV'].reshape(-1,2)).query(a['UV'].reshape(-1,2)); print('uv dense',d.max())
    pb=b['P'].reshape(-1,3)[i]; X=pb[R['i0']].astype(float); F=R['F']; X0=R['X']
    from scipy.sparse import coo_matrix,diags
    n=len(X); s=np.r_[F[:,0],F[:,1],F[:,2]]; t=np.r_[F[:,1],F[:,2],F[:,0]]; M=coo_matrix((np.ones(2*len(s)),(np.r_[s,t],np.r_[t,s])),(n,n)).tocsr(); M.data[:]=1; A1=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
    def sub(P,F):
        e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel()+len(P); m=len(F); a,b,c=i[:m],i[m:2*m],i[2*m:]
        return np.vstack([P,(P[u[:,0]]+P[u[:,1]])/2]),np.vstack([np.stack([F[:,0],a,c],1),np.stack([a,F[:,1],b],1),np.stack([c,b,F[:,2]],1),np.stack([a,b,c],1)])
    P=X; G=F
    for _ in range(2): P,G=sub(P,G)
    assert len(P)==len(R['Pf']) and (G==R['Ff']).all()
    A=R['A']
    for _ in range(3): P=P+.5*(A@P-P)
    # грудь и пах сглажены, как у скульптуры
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; nn=normals(P,G); m=ss(3.2,2.0,np.hypot(x-9.2,y-NIP))*(nn[:,2]>0)+ss(4.5,2.0,x)*ss(74,78,y)*ss(93,88,y)*(z>-4.5); m=np.clip(m,0,1)
    for _ in range(6): m=A@m
    for _ in range(140): P=P+(.6*np.clip(m*1.4,0,1))[:,None]*(A@P-P)
    return P
def surface_f(R,gain=.62):
    """женская фигура: своя форма, та же анатомия мышц, рельеф мягче"""
    P=female(R); Pm,H,hi=surface(R); A=R['A']; N=normals(P,R['Ff']); fine=hi.copy()
    for _ in range(5): fine=.5*fine+.5*(A@fine)
    y,x,z=R['Pf'][:,1],np.abs(R['Pf'][:,0]),R['Pf'][:,2]; br=ss(119,124,y)*ss(143,137,y)*ss(1,3,x)*ss(17,14,x)*(R['N'][:,2]>0)
    for _ in range(20): br=A@br
    cr=ss(5,2.5,x)*ss(76,80,y)*ss(101,95,y); h=(np.clip(fine,-.45,.8)*gain-.09*R['edge'])*R['mf']*(1-.75*br)*(1-cr); Q=P+N*h[:,None]
    j=((R['mf']>0)&(R['mf']<1)).astype(np.float32)
    for _ in range(4): j=A@j
    for _ in range(5): Q=Q+(.45*j)[:,None]*(A@Q-Q)
    return Q,P

import bpy,sys,pickle,re,numpy as np; sys.path.insert(0,'/home/claude/anat')
from warp import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from mathutils.bvhtree import BVHTree
from mathutils import Vector
L=left(); D=np.load('/home/claude/anat/__D.npz'); DP=D['P'].reshape(-1,3).astype(float); DN=D['N'].reshape(-1,3).astype(float); DF=D['IDX'].reshape(-1,3).astype(int); DUV=D['UV'].reshape(-1,2); DW=np.zeros((len(DP),17))
for k in range(4): np.add.at(DW,(np.arange(len(DP)),D['BI'].reshape(-1,4)[:,k].astype(int)),D['BW'].reshape(-1,4)[:,k])
BN=['pelvis','lumbar','thorax','neck','head','uaL','faL','handL','thL','shL','footL','uaR','faR','handR','thR','shR','footR']
# --- второй шаг: сечения совпадают с нашим телом
FOOT=re.compile('foot|hallucis|metatars|cuboid|cuneif|navicul|talus|calcaneus#|phalanx.*toe|phalanx of.*(big|little) toe|plantar',re.I); HAND=re.compile('hand|carpal|phalanx|scaphoid|lunate|triquet|pisif|trapezi(um|oid)|capitate|hamate|pollicis (brev)|FJ.*thumb',re.I); HEADB=re.compile('mandible|parietal|occipital|frontal bone|temporal bone|zygomatic|maxilla|nasal|sphenoid|ethmoid|vomer|concha|lacrimal|palatine|incus|stapes|malleus',re.I)
use={k:v for k,v in L.items() if not HEADB.search(k) and not (HAND.search(k) and 'retinac' not in k) and not (FOOT.search(k) and not re.search('longus|calcaneal',k)) and not re.search('foramen|atlas|coccygeus|pubo|sphincter|perineal|ilio?coccyg|sclera|retina|lens|iris|cornea|vitreous|ciliaris|chamber|lacrimal|tendinous',k,re.I)}
allv=np.vstack([v for v,f in use.values()]); tree=cKDTree(MP); 
bset=[('ua','SL','EL',5),('fa','EL','WL',6),('th','HL','KL',8),('sh','KL','AL',9)]; maps={}
def wsrc(v,name=None):
    d,i=tree.query(v,k=6); return W[i].mean(1)
Wa=wsrc(allv)
for nm,a,b,ix in bset:
    A,Bb=sk[a],sk[b]; T=frame(A,Bb,mc({'ua':'FuL','fa':'FfL','th':'FthL','sh':'FshL'}[nm])); ln=np.linalg.norm(A-Bb)
    def loc(p): q=(p-A)@T; return -q[:,1]/ln,q[:,0],q[:,2]
    r=[]
    for (p,w) in((allv,Wa),(MP,W)):
        s=w[:,ix]>(.55 if ix==9 else .7); t,x,z=loc(p[s]); r.append([t,x,z])
    ts=np.linspace(.12,.92,13); M=[]
    for t0 in ts:
        q=[]
        for t,x,z in r:
            m=np.abs(t-t0)<.05
            q.append([np.percentile(x[m],2),np.percentile(x[m],98),np.percentile(z[m],2),np.percentile(z[m],98)] if m.sum()>25 else [np.nan]*4)
        M.append(q)
    M=np.array(M); ok=~np.isnan(M).any((1,2)); M=M[ok]; tt=ts[ok]
    sx=(M[:,1,1]-M[:,1,0])/(M[:,0,1]-M[:,0,0]); sz=(M[:,1,3]-M[:,1,2])/(M[:,0,3]-M[:,0,2]); ox=(M[:,1,1]+M[:,1,0])/2-sx*(M[:,0,1]+M[:,0,0])/2; oz=(M[:,1,3]+M[:,1,2])/2-sz*(M[:,0,3]+M[:,0,2])/2
    g=lambda a:np.convolve(np.pad(a,1,mode='edge'),[.25,.5,.25],'valid'); sx,sz,ox,oz=[g(np.clip(a,.75,1.6) if i<2 else a) for i,a in enumerate((sx,sz,ox,oz))]
    maps[ix]=(A,T,ln,tt,sx,sz,ox,oz); print(nm,'sx',sx.round(2),'sz',sz.round(2),'ox',ox.round(1),'oz',oz.round(1))
# туловище: по высоте
ys=np.arange(84,148,4.); M=[]
for y0 in ys:
    q=[]
    for p,w in((allv,Wa),(MP,W)):
        c=(w[:,:3].sum(1)>.8)&(np.abs(p[:,1]-y0)<2.2)&(p[:,0]>-.5); u=c&(p[:,0]<7); q.append([np.percentile(p[c,0],99),np.percentile(p[u,2],1.5),np.percentile(p[u,2],98.5)] if u.sum()>15 else [np.nan]*3)
    M.append(q)
M=np.array(M); ok=~np.isnan(M).any((1,2)); M=M[ok]; ty=ys[ok]; g=lambda a:np.convolve(np.pad(a,1,mode='edge'),[.25,.5,.25],'valid')
tsx=g(np.where(ty<124,np.clip(M[:,1,0]/M[:,0,0],.8,1.3),1.0)); tsz=g(np.clip((M[:,1,2]-M[:,1,1])/(M[:,0,2]-M[:,0,1]),.8,1.3)); toz=g((M[:,1,2]+M[:,1,1])/2-tsz*(M[:,0,2]+M[:,0,1])/2); print('trunk',ty,tsx.round(2),tsz.round(2),toz.round(1))
def stage2(p):
    w=wsrc(p); out=np.zeros_like(p); tot=np.zeros(len(p))
    q=p.copy(); q[:,0]*=np.interp(p[:,1],ty,tsx); q[:,2]=p[:,2]*np.interp(p[:,1],ty,tsz)+np.interp(p[:,1],ty,toz); wt=w[:,:5].sum(1); out+=q*wt[:,None]; tot+=wt
    for ix,(A,T,ln,tt,sx,sz,ox,oz) in maps.items():
        l=(p-A)@T; t=-l[:,1]/ln; r=np.stack([l[:,0]*np.interp(t,tt,sx)+np.interp(t,tt,ox),l[:,1],l[:,2]*np.interp(t,tt,sz)+np.interp(t,tt,oz)],1); ww=w[:,ix]+(w[:,7] if ix==6 else 0)+(w[:,10] if ix==9 else 0); out+=(A+r@T.T)*ww[:,None]; tot+=ww
    return np.where(tot[:,None]>.5,out/np.maximum(tot,1e-6)[:,None],p)
use={k:(stage2(v),f) for k,(v,f) in use.items()}
import trimesh
def soft(v,f):
    m=trimesh.Trimesh(v,f,process=False); m.merge_vertices()
    try:
        k=0
        while len(m.faces)<14000 and k<2: a,b=trimesh.remesh.subdivide_loop(m.vertices,m.faces,1); m=trimesh.Trimesh(a,b,process=False); k+=1
    except Exception as e: print('no loop',e); return v,f
    return np.asarray(m.vertices),np.asarray(m.faces)
bad=[]
for k in list(use):
    v,f=use[k]
    if len(f)<9000 and not re.search('vertebra|rib|cartilage',k):
        a,b=soft(v,f)
        if np.isfinite(a).all(): use[k]=(a,b)
pickle.dump(use,open('/home/claude/anat/left.pkl','wb')); print(len(use)); print(sorted(k.split('#')[0] for k in use))

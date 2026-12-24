import pickle,numpy as np,re,sys,fast_simplification as fs
sys.path.insert(0,'/home/claude/anat')
from load import *
import trimesh,os
P=pickle.load(open('parts.pkl','rb'))
D='bp/assets/BodyParts3D_data/'
L=dict(l.rstrip('\n').split('\t')[:2] for l in open(D+'parts_list_e.txt') if '\t' in l)
new={k.split('#')[0].lower():v for k,v in P.items() if k[:2]!='3:'}
X=[];Y=[]
for k,n in L.items():
    q=D+'stl/%s.stl'%k
    if n.lower() in new and os.path.exists(q) and re.search('rib|clavicle|scapula|humerus|deltoid|vertebra|hip|sternum|mandible|parietal|maxilla|femor|gluteus|soleus',n):
        m=trimesh.load(q); b=m.bounds; w=new[n.lower()][0]
        lo,hi=w.min(0),w.max(0)
        a=np.array([[b[0][0],b[0][2],-b[1][1]],[b[1][0],b[1][2],-b[0][1]]]); X+=list(a); Y+=[lo*1000,hi*1000]
X=np.array(X);Y=np.array(Y); T=[]
for c in range(3):
    ok=np.ones(len(X),bool)
    for _ in range(6):
        s,o=np.polyfit(X[ok,c],Y[ok,c],1); r=np.abs(Y[:,c]-s*X[:,c]-o); ok=r<max(2.0,3*np.median(r))
    T.append((s,o)); print('axis',c,s,o,'med err mm',np.median(r),ok.mean(),len(X))
out={}
for k,(v,f) in P.items():
    if k[:2]=='3:':
        if 'gyrus' in k or 'deltoid' in k or 'frontal bone' in k: continue
        w=np.stack([v[:,0],v[:,2],-v[:,1]],1); w=np.stack([w[:,c]*T[c][0]+T[c][1] for c in range(3)],1)/1000
        tgt=6000 if len(f)>60000 else 2500
        if len(f)>tgt: w,f=fs.simplify(w.astype(np.float32),f.astype(np.int32),1-tgt/len(f))
        out[k[2:]]=(np.array(w,float),np.array(f))
    else: out[k]=(v,f)
pickle.dump(out,open('all.pkl','wb')); print(len(out))

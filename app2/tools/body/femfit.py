# женская форма MakeHuman, подогнанная к суставам нашего скелета -> tg/female-fit.target
import json,struct,numpy as np,sys; from scipy.spatial import cKDTree
R='/home/claude/os-app/assets/models/'; b=open(R+'makehuman-male.glb','rb').read(); n,=struct.unpack('<I',b[12:16]); J=json.loads(b[20:20+n]); BIN=b[28+n:]
def acc(i):
    a=J['accessors'][i]
    if 'bufferView' not in a or 'sparse' in a:
        x=np.zeros((a['count'],3)) if 'bufferView' not in a else None
        s=a['sparse']; m=s['count']; it={5121:'u1',5123:'<u2',5125:'<u4'}[s['indices']['componentType']]; g=lambda q:J['bufferViews'][q['bufferView']].get('byteOffset',0)+q.get('byteOffset',0)
        x[np.frombuffer(BIN,it,m,g(s['indices']))]=np.frombuffer(BIN,'<f4',m*3,g(s['values'])).reshape(-1,3); return x
    v=J['bufferViews'][a['bufferView']]; dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); sz=np.dtype(dt).itemsize*k
    if 0: pass
    if st and st!=sz: return np.stack([np.frombuffer(BIN,dt,k,o+st*q) for q in range(a['count'])]).astype(float)
    x=np.frombuffer(BIN,dt,a['count']*k,o).reshape(-1,k).astype(float); return x
lines=open(R+'hm08-base.obj').read().split('\n'); V=np.array([list(map(float,l.split()[1:4])) for l in lines if l.startswith('v ')]); grp={}; g=None
for l in lines:
    if l.startswith('g '): g=l[2:].strip(); grp.setdefault(g,set())
    elif l.startswith('f ') and g: grp[g].update(int(q.split('/')[0])-1 for q in l.split()[1:])
jc={k:np.array(sorted(v)) for k,v in grp.items() if k.startswith('joint')}; print('кубиков суставов',len(jc),list(jc)[:5])
sk=J['skins'][0]; M=acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); JP=np.array([np.linalg.inv(m)[:3,3] for m in M]); names=[J['nodes'][i].get('name') for i in sk['joints']]
par={c:i for i,nd in enumerate(J['nodes']) for c in nd.get('children',[])}; idx={q:i for i,q in enumerate(sk['joints'])}; PA=[idx.get(par.get(q),-1) for q in sk['joints']]
body=max(((m,p) for m in J['meshes'] for p in m['primitives']),key=lambda q:J['accessors'][q[1]['attributes']['POSITION']]['count'])[1]['attributes']; U=acc(body['POSITION']); JJ=acc(body['JOINTS_0']).astype(int); WW=acc(body['WEIGHTS_0']); WW/=np.maximum(WW.sum(1),1e-9)[:,None]
MALE=1
tr=(U.min(0)+U.max(0))/2-(V*.1).min(0)/2-(V*.1).max(0)/2; d,bi=cKDTree(V*.1+tr).query(U); print('совпадение',d.max()); B=(V*.1+tr)
def tg(n):
    D=np.zeros_like(V)
    for l in open('tg/'+n+'.target'):
        q=l.split()
        if len(q)==4 and not l.startswith('#'): D[int(q[0])]+=list(map(float,q[1:]))
    return D
MV=V+sum(tg(r+'-male-young') for r in('african','asian','caucasian'))/3
BM=MV*.1+tr; bbox=None
off=JP[names.index('pelvis')] if 'pelvis' in names else None
cen={k:BM[v].mean(0) for k,v in jc.items()}; keys=list(cen); T=cKDTree(np.array([cen[k] for k in keys])); dj,ij=T.query(JP); print('суставы',len(names),'ошибка',np.sort(dj)[-8:].round(4), [ (names[i],round(dj[i],3)) for i in np.argsort(-dj)[:8]])
def side(v,lo,hi): t=abs(v-.5)/.5; return [('average',1-t),(hi if v>.5 else lo,t)]
MUS,WGT,CUP=[float(x) for x in (sys.argv[1:4] or (.72,.36,.5))]; D=tg('caucasian-female-young')
for m,a in side(MUS,'min','max'):
    for w,c in side(WGT,'min','max'):
        if a*c>1e-6: D+=a*c*(tg('universal-female-young-%smuscle-%sweight'%(m,w))+CUP*tg('female-young-%smuscle-averageweight-averagecup-maxfirmness'%m))
for k,w in(('buttocks-volume-incr',.3),('stomach-tone-incr',.4)): D+=w*tg(k)
Fv=(V+D)*.1+tr
JF=np.array([Fv[jc[keys[ij[i]]]].mean(0)+(JP[i]-cen[keys[ij[i]]]) for i in range(len(JP))]); print({names[i]:keys[ij[i]] for i in range(0,len(JP),4)})
g=(B[bi][:,1].max()-B[bi][:,1].min())/(Fv[bi][:,1].max()-Fv[bi][:,1].min()); print('рост',g)
ch=[[k for k in range(len(PA)) if PA[k]==i] for i in range(len(PA))]
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
p=Fv[bi]; out=np.zeros_like(p)
cnt=lambda i:1+sum(cnt(k) for k in ch[i])
for i in range(len(PA)):
    w=(WW*(JJ==i)).sum(1)
    if w.max()<=0: continue
    A=np.eye(3)*g
    if ch[i]:
        k=max(ch[i],key=lambda q:cnt(q)); a,bv=JF[k]-JF[i],JP[k]-JP[i]
        if np.linalg.norm(a)>.02 and np.linalg.norm(bv)>.02 and len(ch[i])<4:
            u=a/np.linalg.norm(a); r=np.linalg.norm(bv)/np.linalg.norm(a); A=rot(a,bv)@(g*np.eye(3)+(r-g)*np.outer(u,u))
    out+=w[:,None]*(JP[i]+(p-JF[i])@A.T)
# голова: одним куском, без складок
res=np.zeros_like(V); cntv=np.zeros(len(V)); np.add.at(res,bi,out-B[bi]); np.add.at(cntv,bi,1); k=cntv>0; res[k]/=cntv[k][:,None]; res=res/.1-0
m0,p0=max(((m,p) for m in J['meshes'] for p in m['primitives']),key=lambda q:J['accessors'][q[1]['attributes']['POSITION']]['count']); mo=np.zeros_like(U); ws=m0.get('weights') or []
for q,w in zip(p0.get('targets',[]),ws):
    if w: mo+=w*acc(q['POSITION'])
print('мужской морф в модели',np.abs(mo).max(),[round(w,2) for w in ws if w]); r2=np.zeros_like(V); np.add.at(r2,bi,mo); r2[k]/=cntv[k][:,None]; res[k]-=r2[k]/.1
open('tg/female-fit.target','w').write('\n'.join('%d %.5f %.5f %.5f'%(i,*res[i]) for i in np.where(k)[0]))
print('макс',np.abs(out-B[bi]).max())

import sys; sys.path.insert(0,'/home/claude/anat')
from load import *
import trimesh,re,os,pickle
D='/home/claude/anat/bp/assets/BodyParts3D_data/'
L=dict(l.rstrip('\n').split('\t')[:2] for l in open(D+'parts_list_e.txt') if '\t' in l)
out={}
for p in A['parts']:
    if p['system'] in('muscular','connective','integumentary') or re.search('tibialis|fibularis|iliotibial|retinac',p['name']) or p['system']=='skeletal':
        v,f=mesh(p); out[p['name']+'#'+p['id']]=(np.array(v,float),f)
r=[]
for k,n in L.items():
    q=D+'stl/%s.stl'%k
    if os.path.exists(q) and re.search('latissimus|rectus abdominis|internal oblique|masseter|temporalis$|zygomaticus|buccinator|orbicularis|frontal|nasalis|levator lab|depressor|mentalis|risorius|deltoid|occipito',n):
        m=trimesh.load(q); m.merge_vertices(); out['3:'+n+'#'+k]=(m.vertices.copy(),m.faces.copy()); r.append((n,len(m.faces),m.bounds.round(1).tolist()))
print(*r,sep='\n')
for n in out:
    if 'part of right deltoid' in n: print(n,out[n][0].min(0),out[n][0].max(0))
pickle.dump(out,open('/home/claude/anat/parts.pkl','wb')); print(len(out))

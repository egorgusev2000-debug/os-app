import sys,json,ctypes,cv2,numpy as np; sys.path.insert(0,'/home/claude/anat'); sys.path.insert(0,'/home/claude/body')
from shape import *; from scipy.ndimage import distance_transform_edt; from png import rd,wr
S=2048; R=load(); FEM='w' in sys.argv
P,H,hi=surface(R)
if FEM:
    from fem import *; P,_=surface_f(R)
ID,EX,t,c,a,ao,N,cav=paint(R,P); A=R['A']; F=R['Ff'].astype(np.int32)
D=np.load('__D.npz'); DF=D['IDX'].reshape(-1,3).astype(int); DUV=D['UV'].reshape(-1,2); inv=R['inv']; q=inv[DF]; ok=(q[:,0]!=q[:,1])&(q[:,1]!=q[:,2])&(q[:,0]!=q[:,2]); U=DUV[DF[ok]].astype(np.float32)
for _ in range(2):
    m=lambda i,j:(U[:,i]+U[:,j])/2; a_,b_,c_=m(0,1),m(1,2),m(2,0); s=lambda *v:np.stack(v,1); U=np.vstack([s(U[:,0],a_,c_),s(a_,U[:,1],b_),s(c_,b_,U[:,2]),s(a_,b_,c_)])
assert len(U)==len(F)
rng=np.random.default_rng(3); T=rng.random(4096).astype(np.float32)
def n1(x): i=np.floor(x).astype(int); f=x-i; f=f*f*(3-2*f); return T[i&4095]*(1-f)+T[(i+1)&4095]*f
part=R['part']; off=(part*37.7).astype(np.float32)
fib=lambda k,al:n1(c*k+off+al*n1(a*.35+off*3)*2)
w=(1-t)*(ID>0)*np.clip(1-R['edge'],0,1)
g=(fib(1.7,.5)-.5)*.6+(fib(3.1,.4)-.5)*.4
ln=R['line']*R['mf']*np.where(part>=0,1,0); P2=P+N*(w*g*.046-ln*.075)[:,None]; N2=normals(P2,F)
# впадины (0..0.75) и выступающие края (0.75..1) в одном канале; соседние мышцы чуть разные по тону
import re as _re
ridge=np.clip(-cav[0]*6.5-cav[1]*.45,0,1); ridge=ridge*(1-np.clip(ln*1.4,0,1)); q=np.clip(ao,0,1)*(1-.34*np.clip(ln,0,1)); ao=np.where(ridge>.02,.75*q+.25*ridge*q,.75*q)
names=R['names']; hs=lambda n_: (sum(ord(c_)*(i_*7+3) for i_,c_ in enumerate(_re.sub(r'\b(left|right|l|r)\b','',n_.lower())))%97)/96-.5
tone=np.array([hs(names[i_]) for i_ in range(len(names))]+[0],np.float32); tn=np.where(part>=0,tone[part],0)*R['mf']
A_=R['A']
for _ in range(2): tn=A_@tn
# лицо, кисти: родная форма
at=np.concatenate([N2,t[:,None],ao[:,None],c[:,None],a[:,None],w[:,None],tn[:,None]],1).astype(np.float32); k=at.shape[1]
L=ctypes.CDLL('/home/claude/anat/ras.so'); pt=lambda x:x.ctypes.data_as(ctypes.c_void_p); out=np.zeros((S*S,k),np.float32); mk=np.zeros(S*S,np.uint8); idm=np.zeros(S*S,np.uint8); pm=np.zeros(S*S,np.uint8); U=np.ascontiguousarray(U); F=np.ascontiguousarray(F)
L.ras(len(F),k,S,pt(U),pt(F),pt(at),pt(out),pt(mk)); ii=np.ascontiguousarray(ID.astype(np.uint8)); L.near3(len(F),S,pt(U),pt(F),pt(ii),pt(idm)); pp=np.ascontiguousarray((part+1).astype(np.uint8)); L.near3(len(F),S,pt(U),pt(F),pt(pp),pt(pm)); print('покрытие',mk.mean())
o=out.reshape(S,S,k); n=o[...,:3]; n/=np.maximum(np.linalg.norm(n,axis=2),1e-6)[...,None]
cc,aa,ww,of=o[...,5],o[...,6],o[...,7],pm.reshape(S,S)*37.7
fx=lambda q,al:n1(cc*q+of+al*n1(aa*.35+of*3)*2)
f=.5+((fx(3.1,.4)-.5)*.45+(fx(7.3,.5)-.5)*.55+(fx(15.,.6)-.5)*.45)*ww+o[...,8]*.17
jump=np.maximum(np.abs(np.diff(cc,axis=0,prepend=cc[:1])),np.abs(np.diff(cc,axis=1,prepend=cc[:,:1])))>.6; f[cv2.dilate(jump.astype(np.uint8),np.ones((3,3)))>0]=.5
_,(iy,ix)=distance_transform_edt(mk.reshape(S,S)==0,return_indices=True)
pad=lambda x:x[iy,ix]
nm=np.clip((pad(n)*.5+.5)*255+.5,0,255).astype(np.uint8); dm=np.clip(np.stack([pad(o[...,3]),pad(o[...,4]),pad(f)],2)*255+.5,0,255).astype(np.uint8)
j=[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
O='/home/claude/final3/'; W='w' if FEM else ''; cv2.imwrite(O+'an'+W+'.jpg',nm[...,::-1],j); j[1]=84; cv2.imwrite(O+'ad'+W+'.jpg',dm[...,::-1],j)
cv2.imwrite(O+'am.png',pad(idm.reshape(S,S)),[cv2.IMWRITE_PNG_COMPRESSION,9])
# геометрия: сдвиги вершин плотной сетки, номер мышцы и «брюшко»
DP=D['P'].reshape(-1,3); nw=inv.max()+1; tgt=P[:nw][inv]; dv=tgt-DP; print('макс сдвиг',np.abs(dv).max(),(np.abs(dv)>2.54).mean())
if FEM:
    sc=np.abs(dv).max()/127; wr('/home/claude/final3/bodyw.png',np.clip(np.round(dv/sc),-127,127).astype(np.int8).tobytes()); json.dump(dict(sc=sc,feat=json.load(open('/home/claude/body/featw.json'))),open('metaw.json','w')); print('w',sc); sys.exit()

b=((1-t)*(ID>0)*(ID<60)).astype(np.float32); e=np.clip(1-R['edge'],0,1); b=b*e
for _ in range(25): b=A@b
b=np.clip(b*b*1.15,0,1)
sc=3.8/127; blob=np.clip(np.round(dv/sc),-127,127).astype(np.int8).tobytes()+ID[:nw][inv].astype(np.uint8).tobytes()+(b[:nw][inv]*255).astype(np.uint8).tobytes()
d=rd('/home/claude/final3/body.png')[:759064]; wr('/home/claude/final3/body.png',bytes(d)+blob)
json.dump(dict(G=R['G'],EX=EX,n=len(DP),len=len(d)+len(blob)),open('meta.json','w')); print(open('meta.json').read())
